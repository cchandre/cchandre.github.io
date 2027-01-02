#!/usr/bin/env python3
"""Fetch weekly visitor metrics (including countries and towns/cities) from Umami Cloud API.

Environment variables:
  UMAMI_API_KEY     (required) API key created in Umami Cloud -> Settings -> API keys
  UMAMI_WEBSITE_ID  (optional) Defaults to cristel.chandre.fr website ID
  UMAMI_API_BASE    (optional) Defaults to https://api.umami.is/v1
  REPORT_DAYS       (optional) Lookback window in days (default: 7)
  GITHUB_STEP_SUMMARY (optional) Path to GitHub Actions step summary markdown file

Optional email delivery (set either Resend OR SMTP):
  REPORT_EMAIL      Recipient email address (e.g. cristel.chandre@cnrs.fr)
  RESEND_API_KEY    Resend API key (https://resend.com — free tier 3,000 emails/mo)
  RESEND_FROM       Sender address (default: Website Stats <onboarding@resend.dev>)
  SMTP_HOST         SMTP server host (e.g. smtp.gmail.com)
  SMTP_PORT         SMTP port (default: 587)
  SMTP_USER         SMTP username
  SMTP_PASS         SMTP password / app password
"""

import datetime
import html
import json
import os
import smtplib
import sys
import urllib.error
import urllib.parse
import urllib.request
from email.message import EmailMessage

DEFAULT_WEBSITE_ID = "304ddf73-6fa3-41d3-9e17-1a86f09500cd"
DEFAULT_API_BASE = "https://api.umami.is/v1"

COUNTRY_NAMES = {
    "FR": "France", "US": "United States", "GB": "United Kingdom", "DE": "Germany",
    "IT": "Italy", "ES": "Spain", "CH": "Switzerland", "BE": "Belgium", "NL": "Netherlands",
    "CA": "Canada", "JP": "Japan", "CN": "China", "IN": "India", "BR": "Brazil",
    "AU": "Australia", "SE": "Sweden", "NO": "Norway", "DK": "Denmark", "FI": "Finland",
    "AT": "Austria", "PT": "Portugal", "PL": "Poland", "CZ": "Czechia", "GR": "Greece",
    "IE": "Ireland", "IL": "Israel", "KR": "South Korea", "SG": "Singapore", "TW": "Taiwan",
    "MX": "Mexico", "AR": "Argentina", "CL": "Chile", "RU": "Russia", "TR": "Turkey",
    "ZA": "South Africa", "NZ": "New Zealand", "HU": "Hungary", "RO": "Romania",
    "MA": "Morocco", "TN": "Tunisia", "DZ": "Algeria", "LU": "Luxembourg",
}


def country_label(code: str) -> str:
    if not code:
        return "(Unknown)"
    up = code.strip().upper()
    if len(up) == 2 and up.isalpha():
        flag = "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in up)
        name = COUNTRY_NAMES.get(up, up)
        return f"{flag} {name}"
    return code


def umami_get(base: str, path: str, params: dict, api_key: str):
    qs = urllib.parse.urlencode(params)
    url = f"{base.rstrip('/')}/{path.lstrip('/')}?{qs}"
    headers_list = [
        {"Accept": "application/json", "x-umami-api-key": api_key, "User-Agent": "cchandre-weekly-stats/1.0"},
        {"Accept": "application/json", "Authorization": f"Bearer {api_key}", "User-Agent": "cchandre-weekly-stats/1.0"},
    ]
    last_err = None
    for hdrs in headers_list:
        req = urllib.request.Request(url, headers=hdrs)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (401, 403):
                continue
            raise
    raise last_err


def stat_val(stats: dict, key: str):
    raw = stats.get(key, 0)
    if isinstance(raw, dict):
        return int(raw.get("value", 0) or 0), int(raw.get("prev", 0) or 0)
    return int(raw or 0), None


def fmt_delta(val: int, prev) -> str:
    if prev is None:
        return ""
    if prev == 0:
        return " (new)" if val > 0 else ""
    pct = round(((val - prev) / prev) * 100)
    sign = "+" if pct > 0 else ""
    return f" ({sign}{pct}% vs prev)"


def fmt_duration(total_sec: int, visits: int) -> str:
    if visits <= 0 or total_sec <= 0:
        return "0s"
    avg = round(total_sec / visits)
    mins, secs = divmod(avg, 60)
    return f"{mins}m {secs:02d}s" if mins else f"{secs}s"


def fetch_metrics(base: str, website_id: str, mtype: str, start_ms: int, end_ms: int, api_key: str, limit: int = 15):
    try:
        data = umami_get(
            base,
            f"websites/{website_id}/metrics",
            {"startAt": start_ms, "endAt": end_ms, "type": mtype, "limit": limit},
            api_key,
        )
        return data if isinstance(data, list) else []
    except urllib.error.HTTPError:
        return []


def build_markdown(period_label: str, stats: dict, countries: list, cities: list, pages: list, referrers: list) -> str:
    pv, pv_prev = stat_val(stats, "pageviews")
    vis, vis_prev = stat_val(stats, "visitors")
    vst, vst_prev = stat_val(stats, "visits")
    bnc, _ = stat_val(stats, "bounces")
    tt, _ = stat_val(stats, "totaltime")
    bounce_rate = f"{round((bnc / vst) * 100)}%" if vst > 0 else "—"
    avg_time = fmt_duration(tt, vst)

    lines = [
        f"# Weekly Website Metrics — cristel.chandre.fr",
        f"**Period:** {period_label}",
        "",
        "## Overview",
        "| Metric | Value |",
        "| --- | --- |",
        f"| **Unique Visitors** | {vis}{fmt_delta(vis, vis_prev)} |",
        f"| **Visits** | {vst}{fmt_delta(vst, vst_prev)} |",
        f"| **Pageviews** | {pv}{fmt_delta(pv, pv_prev)} |",
        f"| **Avg. Visit Time** | {avg_time} |",
        f"| **Bounce Rate** | {bounce_rate} |",
        "",
    ]

    def add_table(title: str, rows: list, col_label: str, formatter=None):
        lines.append(f"## {title}")
        if not rows:
            lines.append("_No data recorded for this period._\n")
            return
        lines.append(f"| {col_label} | Visitors |")
        lines.append("| --- | ---: |")
        for r in rows[:15]:
            x = r.get("x") or "(Direct / Unknown)"
            if formatter:
                x = formatter(x)
            y = r.get("y", 0)
            lines.append(f"| {x} | {y} |")
        lines.append("")

    add_table("Top Countries", countries, "Country", country_label)
    add_table("Top Towns / Cities", cities, "City")
    add_table("Top Pages", pages, "Page")
    add_table("Top Referrers", referrers, "Referrer")

    lines.append("---")
    lines.append("Full dashboard: https://cloud.umami.is/")
    return "\n".join(lines)


def build_html(period_label: str, stats: dict, countries: list, cities: list, pages: list, referrers: list) -> str:
    pv, pv_prev = stat_val(stats, "pageviews")
    vis, vis_prev = stat_val(stats, "visitors")
    vst, vst_prev = stat_val(stats, "visits")
    bnc, _ = stat_val(stats, "bounces")
    tt, _ = stat_val(stats, "totaltime")
    bounce_rate = f"{round((bnc / vst) * 100)}%" if vst > 0 else "—"
    avg_time = fmt_duration(tt, vst)

    def html_table(title: str, rows: list, col_label: str, formatter=None):
        if not rows:
            return f"<h3 style='margin:22px 0 8px;color:#18181b'>{html.escape(title)}</h3><p style='color:#6b7280'>No data recorded for this period.</p>"
        trs = []
        for r in rows[:15]:
            x = r.get("x") or "(Direct / Unknown)"
            if formatter:
                x = formatter(x)
            y = r.get("y", 0)
            trs.append(
                f"<tr><td style='padding:6px 8px;border-bottom:1px solid #f0f0f0'>{html.escape(str(x))}</td>"
                f"<td style='padding:6px 8px;border-bottom:1px solid #f0f0f0;text-align:right;font-family:monospace'>{y}</td></tr>"
            )
        return (
            f"<h3 style='margin:22px 0 8px;color:#18181b'>{html.escape(title)}</h3>"
            f"<table style='width:100%;border-collapse:collapse;font-size:14px'>"
            f"<thead><tr><th style='text-align:left;padding:6px 8px;border-bottom:2px solid #ff7f4f'>{html.escape(col_label)}</th>"
            f"<th style='text-align:right;padding:6px 8px;border-bottom:2px solid #ff7f4f'>Visitors</th></tr></thead>"
            f"<tbody>{''.join(trs)}</tbody></table>"
        )

    return f"""<!doctype html>
<html><body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#18181b;max-width:640px;margin:0 auto;padding:20px">
  <div style="border-top:3px solid #ff7f4f;padding-top:14px">
    <h2 style="margin:0 0 4px;color:#ff7f4f">cristel.chandre.fr — Weekly Traffic</h2>
    <p style="margin:0 0 18px;color:#6b7280;font-size:14px">{html.escape(period_label)}</p>
    <table style="width:100%;border-collapse:collapse;background:#fafafa;border:1px solid #e5e7eb;border-radius:6px">
      <tr>
        <td style="padding:12px;text-align:center"><div style="font-size:22px;font-weight:700">{vis}</div><div style="font-size:12px;color:#6b7280">Visitors{html.escape(fmt_delta(vis, vis_prev))}</div></td>
        <td style="padding:12px;text-align:center"><div style="font-size:22px;font-weight:700">{vst}</div><div style="font-size:12px;color:#6b7280">Visits{html.escape(fmt_delta(vst, vst_prev))}</div></td>
        <td style="padding:12px;text-align:center"><div style="font-size:22px;font-weight:700">{pv}</div><div style="font-size:12px;color:#6b7280">Pageviews{html.escape(fmt_delta(pv, pv_prev))}</div></td>
        <td style="padding:12px;text-align:center"><div style="font-size:22px;font-weight:700">{avg_time}</div><div style="font-size:12px;color:#6b7280">Avg. Time (Bounce {bounce_rate})</div></td>
      </tr>
    </table>
    {html_table("Top Countries", countries, "Country", country_label)}
    {html_table("Top Towns / Cities", cities, "City")}
    {html_table("Top Pages", pages, "Page")}
    {html_table("Top Referrers", referrers, "Referrer")}
    <p style="margin-top:24px;font-size:13px;color:#6b7280">
      Full interactive dashboard: <a href="https://cloud.umami.is/" style="color:#d95326">cloud.umami.is</a>
    </p>
  </div>
</body></html>"""


def send_via_resend(api_key: str, to_email: str, subject: str, html_body: str, text_body: str):
    sender = os.environ.get("RESEND_FROM") or "Website Stats <onboarding@resend.dev>"
    payload = json.dumps({"from": sender, "to": [to_email], "subject": subject, "html": html_body, "text": text_body}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        print("Resend email sent:", resp.status)


def send_via_smtp(host: str, port: int, user: str, password: str, to_email: str, subject: str, html_body: str, text_body: str):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_email
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")
    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=20) as s:
            s.login(user, password)
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=20) as s:
            s.starttls()
            s.login(user, password)
            s.send_message(msg)
    print(f"SMTP email sent to {to_email}")


def main() -> int:
    api_key = os.environ.get("UMAMI_API_KEY", "").strip()
    if not api_key:
        print("UMAMI_API_KEY secret is not configured yet. Add it in GitHub repo Settings -> Secrets and variables -> Actions.", file=sys.stderr)
        return 1

    website_id = os.environ.get("UMAMI_WEBSITE_ID", DEFAULT_WEBSITE_ID).strip() or DEFAULT_WEBSITE_ID
    api_base = os.environ.get("UMAMI_API_BASE", DEFAULT_API_BASE).strip() or DEFAULT_API_BASE
    days = int(os.environ.get("REPORT_DAYS", "7") or "7")

    now = datetime.datetime.now(datetime.timezone.utc)
    start = now - datetime.timedelta(days=days)
    start_ms = int(start.timestamp() * 1000)
    end_ms = int(now.timestamp() * 1000)
    period_label = f"{start.strftime('%Y-%m-%d')} to {now.strftime('%Y-%m-%d')} (UTC)"

    stats = umami_get(api_base, f"websites/{website_id}/stats", {"startAt": start_ms, "endAt": end_ms}, api_key)
    countries = fetch_metrics(api_base, website_id, "country", start_ms, end_ms, api_key)
    cities = fetch_metrics(api_base, website_id, "city", start_ms, end_ms, api_key)
    pages = fetch_metrics(api_base, website_id, "path", start_ms, end_ms, api_key)
    if not pages:
        pages = fetch_metrics(api_base, website_id, "url", start_ms, end_ms, api_key)
    referrers = fetch_metrics(api_base, website_id, "referrer", start_ms, end_ms, api_key)

    md = build_markdown(period_label, stats, countries, cities, pages, referrers)
    print(md)

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as f:
            f.write(md + "\n")

    to_email = os.environ.get("REPORT_EMAIL", "").strip()
    resend_key = os.environ.get("RESEND_API_KEY", "").strip()
    smtp_host = os.environ.get("SMTP_HOST", "").strip()
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = os.environ.get("SMTP_PASS", "").strip()
    subject = f"Weekly Website Stats ({start.strftime('%b %d')}–{now.strftime('%b %d')}) — cristel.chandre.fr"

    if to_email and resend_key:
        html_body = build_html(period_label, stats, countries, cities, pages, referrers)
        send_via_resend(resend_key, to_email, subject, html_body, md)
    elif to_email and smtp_host and smtp_user and smtp_pass:
        html_body = build_html(period_label, stats, countries, cities, pages, referrers)
        port = int(os.environ.get("SMTP_PORT", "587") or "587")
        send_via_smtp(smtp_host, port, smtp_user, smtp_pass, to_email, subject, html_body, md)
    else:
        print("\nNote: Report written to GitHub Actions Summary. Set REPORT_EMAIL + RESEND_API_KEY (or SMTP_HOST/USER/PASS) secrets to also receive it by email.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
