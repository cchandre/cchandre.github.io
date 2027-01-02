(function () {
  "use strict";

  const SESSION_KEY = "cc_admin_session_token";
  const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const CATEGORY_META = {
    "peer-review": { label: "Peer Review & Editorial", icon: "fa-solid fa-pen-nib" },
    integrity: { label: "Research Integrity", icon: "fa-solid fa-shield-halved" },
    publishing: { label: "Open Science & Publishing", icon: "fa-solid fa-book-open" },
    policy: { label: "Academia & Policy", icon: "fa-solid fa-landmark" },
    society: { label: "Diversity & Society", icon: "fa-solid fa-users" },
  };

  function encodeBase64Utf8(str) {
    const bytes = new TextEncoder().encode(str);
    let bin = "";
    for (let i = 0; i < bytes.length; i++) {
      bin += String.fromCharCode(bytes[i]);
    }
    return btoa(bin);
  }

  function decodeBase64Utf8(b64) {
    const bin = atob(b64.replace(/\s+/g, ""));
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) {
      bytes[i] = bin.charCodeAt(i);
    }
    return new TextDecoder("utf-8").decode(bytes);
  }

  function q(val) {
    return JSON.stringify(String(val || "").trim());
  }

  function escHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  document.addEventListener("DOMContentLoaded", function () {
    const backdrop = document.getElementById("cc-admin-modal");
    const form = document.getElementById("cc-admin-form");
    const statusEl = document.getElementById("cc-admin-status");
    const submitBtn = document.getElementById("cc-admin-submit");
    const tokenInput = document.getElementById("admin-token");
    const rememberChk = document.getElementById("admin-session-remember");
    if (!backdrop || !form) return;

    const adminType = form.dataset.adminType;
    const repo = form.dataset.repo;
    const filePath = form.dataset.file;

    // Prefill default date/year
    const now = new Date();
    const groupInput = document.getElementById("press-group");
    if (groupInput && !groupInput.value) groupInput.value = String(now.getFullYear());
    const dateInput = document.getElementById("res-date");
    if (dateInput && !dateInput.value) dateInput.value = MONTHS[now.getMonth()] + " " + now.getFullYear();

    function openModal() {
      const saved = sessionStorage.getItem(SESSION_KEY);
      if (saved && tokenInput && !tokenInput.value) {
        tokenInput.value = saved;
      }
      statusEl.textContent = "";
      statusEl.className = "cc-modal-status";
      backdrop.classList.add("is-open");
      backdrop.setAttribute("aria-hidden", "false");
    }

    function closeModal() {
      backdrop.classList.remove("is-open");
      backdrop.setAttribute("aria-hidden", "true");
    }

    document.querySelectorAll("[data-admin-open]").forEach(function (btn) {
      btn.addEventListener("click", openModal);
    });
    document.querySelectorAll("[data-admin-close]").forEach(function (btn) {
      btn.addEventListener("click", closeModal);
    });
    backdrop.addEventListener("click", function (e) {
      if (e.target === backdrop) closeModal();
    });

    // Keyboard shortcut: Shift + A (when not typing in an input)
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && backdrop.classList.contains("is-open")) {
        closeModal();
        return;
      }
      const tag = (document.activeElement && document.activeElement.tagName) || "";
      if (e.shiftKey && (e.key === "A" || e.key === "a") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
        e.preventDefault();
        openModal();
      }
    });

    // Auto-open via ?admin=1
    if (new URLSearchParams(window.location.search).get("admin") === "1") {
      openModal();
    }

    function setStatus(kind, htmlMsg) {
      statusEl.className = "cc-modal-status is-" + kind;
      statusEl.innerHTML = htmlMsg;
    }

    function buildPressYamlBlock(fd) {
      const lines = [
        "  - group: " + q(fd.get("group")),
        "    category: " + q(fd.get("category")),
        "    title: " + q(fd.get("title")),
        "    url: " + q(fd.get("url")),
        "    source: " + q(fd.get("source")),
      ];
      const note = (fd.get("note") || "").trim();
      if (note) lines.push("    note: " + q(note));
      return lines.join("\n") + "\n";
    }

    function buildResearchYamlBlock(fd) {
      const lines = [
        "- date: " + q(fd.get("date")),
        "  title: " + q(fd.get("title")),
        "  summary: " + q(fd.get("summary")),
      ];
      const links = [];
      for (let i = 1; i <= 2; i++) {
        const lbl = (fd.get("link" + i + "_label") || "").trim();
        const url = (fd.get("link" + i + "_url") || "").trim();
        if (lbl && url) links.push({ label: lbl, url: url });
      }
      if (links.length) {
        lines.push("  links:");
        links.forEach(function (l) {
          lines.push("    - label: " + q(l.label));
          lines.push("      url: " + q(l.url));
        });
      }
      return lines.join("\n") + "\n\n";
    }

    function prependToDom(fd) {
      if (adminType === "press") {
        const root = document.querySelector(".cc-press-sections");
        if (!root) return;
        const grp = (fd.get("group") || "").trim();
        const cat = fd.get("category");
        const meta = CATEGORY_META[cat] || { label: cat, icon: "fa-solid fa-bookmark" };
        let ul = root.querySelector('ul.cc-press-list[data-group="' + CSS.escape(grp) + '"]');
        if (!ul) {
          const h2 = document.createElement("h2");
          h2.textContent = grp;
          ul = document.createElement("ul");
          ul.className = "cc-press-list";
          ul.dataset.group = grp;
          root.prepend(ul);
          root.prepend(h2);
        }
        const li = document.createElement("li");
        li.dataset.cat = cat;
        const note = (fd.get("note") || "").trim();
        li.innerHTML =
          '<span class="cc-cat-icon" title="' + escHtml(meta.label) + '"><i class="' + meta.icon + '"></i></span>' +
          '<a href="' + escHtml(fd.get("url")) + '" target="_blank" rel="noopener noreferrer">' + escHtml(fd.get("title")) + "</a>" +
          '<span class="cc-source">' + escHtml(fd.get("source")) + "</span>" +
          (note ? '<div class="cc-note">' + escHtml(note) + "</div>" : "");
        ul.prepend(li);
      } else if (adminType === "research") {
        const list = document.getElementById("cc-research-highlights");
        if (!list) return;
        const row = document.createElement("div");
        row.className = "cc-row";
        const linksHtml = [];
        for (let i = 1; i <= 2; i++) {
          const lbl = (fd.get("link" + i + "_label") || "").trim();
          const url = (fd.get("link" + i + "_url") || "").trim();
          if (lbl && url) {
            linksHtml.push('<a href="' + escHtml(url) + '" target="_blank" rel="noopener noreferrer">' + escHtml(lbl) + "</a>");
          }
        }
        row.innerHTML =
          '<div class="cc-date">' + escHtml(fd.get("date")) + "</div>" +
          '<div class="cc-row-body">' +
          "<h3>" + escHtml(fd.get("title")) + "</h3>" +
          "<p>" + escHtml(fd.get("summary")) + "</p>" +
          (linksHtml.length ? "<p>" + linksHtml.join(" · ") + "</p>" : "") +
          "</div>";
        list.prepend(row);
      }
    }

    form.addEventListener("submit", async function (e) {
      e.preventDefault();
      const fd = new FormData(form);
      const token = (fd.get("password") || "").trim();
      const branch = fd.get("branch") || "al-folio";
      if (!token) {
        setStatus("error", "Please enter your GitHub access token.");
        return;
      }

      if (rememberChk && rememberChk.checked) {
        sessionStorage.setItem(SESSION_KEY, token);
      } else {
        sessionStorage.removeItem(SESSION_KEY);
      }

      submitBtn.disabled = true;
      setStatus("info", "Fetching latest file from GitHub…");

      const apiBase = "https://api.github.com/repos/" + repo + "/contents/" + filePath;
      const headers = {
        Authorization: "Bearer " + token,
        Accept: "application/vnd.github+json",
        "Content-Type": "application/json",
      };

      try {
        const getResp = await fetch(apiBase + "?ref=" + encodeURIComponent(branch), { headers: headers });
        if (getResp.status === 401 || getResp.status === 403) {
          throw new Error("Authentication failed. Verify your fine-grained GitHub token has Contents: Read & write permission.");
        }
        if (!getResp.ok) {
          throw new Error("Could not read " + filePath + " on branch '" + branch + "' (HTTP " + getResp.status + ").");
        }
        const fileData = await getResp.json();
        const currentContent = decodeBase64Utf8(fileData.content);

        let updatedContent;
        if (adminType === "press") {
          const marker = "\nitems:\n";
          const idx = currentContent.indexOf(marker);
          if (idx === -1) throw new Error("Could not locate 'items:' section in _data/press.yml.");
          const insertAt = idx + marker.length;
          updatedContent = currentContent.slice(0, insertAt) + buildPressYamlBlock(fd) + currentContent.slice(insertAt);
        } else {
          const block = buildResearchYamlBlock(fd);
          const firstEntry = currentContent.search(/^- /m);
          if (firstEntry === -1) {
            updatedContent = currentContent.trimEnd() + "\n\n" + block;
          } else {
            updatedContent = currentContent.slice(0, firstEntry) + block + currentContent.slice(firstEntry);
          }
        }

        setStatus("info", "Committing to branch '" + escHtml(branch) + "'…");
        const title = (fd.get("title") || "").trim();
        const commitMsg = (adminType === "press" ? "Add press item: " : "Add research highlight: ") + title.slice(0, 72);

        const putResp = await fetch(apiBase, {
          method: "PUT",
          headers: headers,
          body: JSON.stringify({
            message: commitMsg,
            content: encodeBase64Utf8(updatedContent),
            sha: fileData.sha,
            branch: branch,
          }),
        });

        if (!putResp.ok) {
          const errJson = await putResp.json().catch(function () { return {}; });
          throw new Error(errJson.message || "GitHub commit failed (HTTP " + putResp.status + ").");
        }

        const result = await putResp.json();
        const commitUrl = result.commit && result.commit.html_url ? result.commit.html_url : "https://github.com/" + repo + "/actions";
        prependToDom(fd);

        // Reset item fields while preserving token/branch
        ["title", "url", "source", "note", "summary", "link1_label", "link1_url", "link2_label", "link2_url"].forEach(function (name) {
          const el = form.elements[name];
          if (el) el.value = "";
        });

        setStatus(
          "success",
          'Published! <a href="' + escHtml(commitUrl) + '" target="_blank" rel="noopener noreferrer">View commit</a> · ' +
          '<a href="https://github.com/' + repo + '/actions" target="_blank" rel="noopener noreferrer">Track deploy (~1–2 min)</a>'
        );
      } catch (err) {
        setStatus("error", escHtml(err.message || String(err)));
      } finally {
        submitBtn.disabled = false;
      }
    });
  });
})();
