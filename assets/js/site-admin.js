(function () {
  "use strict";

  const SESSION_KEY = "cc_admin_session_token";
  const UI_UNLOCK_KEY = "cc_admin_ui_unlocked";
  const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const CATEGORY_META = {
    "peer-review": { label: "Peer Review & Editorial", icon: "fa-solid fa-pen-nib" },
    integrity: { label: "Research Integrity", icon: "fa-solid fa-shield-halved" },
    publishing: { label: "Open Science & Publishing", icon: "fa-solid fa-book-open" },
    policy: { label: "Academia & Policy", icon: "fa-solid fa-landmark" },
    society: { label: "Diversity & Society", icon: "fa-solid fa-users", svg: "/assets/img/icons/diversity_rainbow.svg" },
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

  function stripTags(str) {
    return String(str || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
  }

  function unquoteYamlVal(raw) {
    const s = raw.trim();
    if (s.startsWith('"') && s.endsWith('"')) {
      try {
        return JSON.parse(s);
      } catch (_) {
        return s.slice(1, -1);
      }
    }
    if (s.startsWith("'") && s.endsWith("'")) {
      return s.slice(1, -1).replace(/''/g, "'");
    }
    return s;
  }

  function extractField(block, fieldName) {
    const re = new RegExp("^\\s*(?:-\\s+)?" + fieldName + ":\\s*(.+)$", "m");
    const m = block.match(re);
    return m ? unquoteYamlVal(m[1]) : "";
  }

  function splitPressYaml(yamlText) {
    const marker = "\nitems:\n";
    const idx = yamlText.indexOf(marker);
    if (idx === -1) throw new Error("Could not locate 'items:' section in _data/press.yml.");
    const prefix = yamlText.slice(0, idx + marker.length);
    const itemsPart = yamlText.slice(idx + marker.length);
    const blocks = itemsPart.split(/(?=^  - )/m).filter(function (b) { return b.trim().length > 0; });
    return { prefix: prefix, blocks: blocks };
  }

  function splitResearchYaml(yamlText) {
    const firstIdx = yamlText.search(/^- /m);
    if (firstIdx === -1) throw new Error("Could not locate entries in _data/research_highlights.yml.");
    const prefix = yamlText.slice(0, firstIdx);
    const body = yamlText.slice(firstIdx);
    const blocks = body.split(/(?=^- )/m).filter(function (b) { return b.trim().length > 0; });
    return { prefix: prefix, blocks: blocks };
  }

  function removePressItemsFromYaml(yamlText, targets) {
    const parsed = splitPressYaml(yamlText);
    const targetKeys = new Set(targets.map(function (t) { return (t.url || "") + "|||" + (t.title || ""); }));
    let removed = 0;
    const kept = parsed.blocks.filter(function (b) {
      const key = extractField(b, "url") + "|||" + extractField(b, "title");
      if (targetKeys.has(key)) {
        removed += 1;
        return false;
      }
      return true;
    });
    if (removed === 0) throw new Error("None of the selected items matched the current _data/press.yml on GitHub.");
    return { content: parsed.prefix + kept.join(""), removed: removed };
  }

  function replacePressItemInYaml(yamlText, target, newBlock) {
    const parsed = splitPressYaml(yamlText);
    const exactKey = (target.url || "") + "|||" + (target.title || "");
    let idx = parsed.blocks.findIndex(function (b) {
      return extractField(b, "url") + "|||" + extractField(b, "title") === exactKey;
    });
    if (idx === -1 && target.title) {
      idx = parsed.blocks.findIndex(function (b) {
        return extractField(b, "title") === target.title;
      });
    }
    if (idx === -1) throw new Error("Could not locate this item in _data/press.yml on GitHub.");
    parsed.blocks[idx] = newBlock;
    return parsed.prefix + parsed.blocks.join("");
  }

  function removeResearchItemsFromYaml(yamlText, targets) {
    const parsed = splitResearchYaml(yamlText);
    const targetKeys = new Set(targets.map(function (t) { return (t.date || "") + "|||" + (t.title || ""); }));
    let removed = 0;
    const kept = parsed.blocks.filter(function (b) {
      const key = extractField(b, "date") + "|||" + extractField(b, "title");
      if (targetKeys.has(key)) {
        removed += 1;
        return false;
      }
      return true;
    });
    if (removed === 0) throw new Error("None of the selected highlights matched the current _data/research_highlights.yml on GitHub.");
    return { content: parsed.prefix + kept.join(""), removed: removed };
  }

  function replaceResearchItemInYaml(yamlText, target, newBlock) {
    const parsed = splitResearchYaml(yamlText);
    const exactKey = (target.date || "") + "|||" + (target.title || "");
    let idx = parsed.blocks.findIndex(function (b) {
      return extractField(b, "date") + "|||" + extractField(b, "title") === exactKey;
    });
    if (idx === -1 && target.title) {
      idx = parsed.blocks.findIndex(function (b) {
        return extractField(b, "title") === target.title;
      });
    }
    if (idx === -1) throw new Error("Could not locate this highlight in _data/research_highlights.yml on GitHub.");
    parsed.blocks[idx] = newBlock;
    return parsed.prefix + parsed.blocks.join("");
  }

  function initSiteAdmin() {
    const addBackdrop = document.getElementById("cc-admin-modal");
    const addForm = document.getElementById("cc-admin-form");
    const modalTitle = document.getElementById("cc-modal-title");
    const addStatus = document.getElementById("cc-admin-status");
    const addSubmit = document.getElementById("cc-admin-submit");
    const addToken = document.getElementById("admin-token");
    const addRemember = document.getElementById("admin-session-remember");
    const doiInput = document.getElementById("doi-autofill-input");
    const doiBtn = document.getElementById("doi-autofill-btn");

    const manageRoot = document.getElementById("cc-manage-root");
    const manageBar = document.getElementById("cc-manage-bar");
    const manageCount = document.getElementById("cc-manage-count");
    const manageSelectAll = document.getElementById("cc-manage-select-all");
    const manageClear = document.getElementById("cc-manage-clear");
    const manageRemoveBtn = document.getElementById("cc-manage-remove");
    const manageDoneBtn = document.getElementById("cc-manage-done");

    const removeBackdrop = document.getElementById("cc-remove-modal");
    const removeForm = document.getElementById("cc-remove-form");
    const removePreview = document.getElementById("cc-remove-preview");
    const removeStatus = document.getElementById("cc-remove-status");
    const removeSubmit = document.getElementById("cc-remove-submit");
    const removeToken = document.getElementById("remove-token");
    const removeRemember = document.getElementById("remove-session-remember");
    const authBackdrop = document.getElementById("cc-auth-modal");
    const authForm = document.getElementById("cc-auth-form");
    const authToken = document.getElementById("auth-token");
    const authStatus = document.getElementById("cc-auth-status");
    const authSubmit = document.getElementById("cc-auth-submit");
    const unlockBtns = Array.from(document.querySelectorAll("[data-admin-unlock]"));

    if (!addBackdrop || !addForm) return;

    const adminType = addForm.dataset.adminType;
    const repo = addForm.dataset.repo;
    const filePath = addForm.dataset.file;
    let editingTarget = null;
    let pendingAuthAction = "scroll";

    function resetFormDefaults() {
      const now = new Date();
      ["title", "url", "source", "note", "summary", "image", "icon", "link1_label", "link1_url", "link2_label", "link2_url"].forEach(function (name) {
        const el = addForm.elements[name];
        if (el) el.value = "";
      });
      if (doiInput) doiInput.value = "";
      const groupInput = document.getElementById("press-group");
      if (groupInput) groupInput.value = String(now.getFullYear());
      const dateInput = document.getElementById("res-date");
      if (dateInput) dateInput.value = MONTHS[now.getMonth()] + " " + now.getFullYear();
    }

    resetFormDefaults();

    function hydrateToken(inputEl) {
      const saved = sessionStorage.getItem(SESSION_KEY);
      if (saved && inputEl && !inputEl.value) inputEl.value = saved;
    }

    function setAdminUnlocked(on) {
      document.body.classList.toggle("cc-admin-unlocked", on);
      if (on) {
        sessionStorage.setItem(UI_UNLOCK_KEY, "1");
      } else {
        sessionStorage.removeItem(UI_UNLOCK_KEY);
        sessionStorage.removeItem(SESSION_KEY);
        if (addToken) addToken.value = "";
        if (removeToken) removeToken.value = "";
        if (authToken) authToken.value = "";
        setManageMode(false);
      }
      unlockBtns.forEach(function (btn) {
        btn.setAttribute("aria-pressed", on ? "true" : "false");
        btn.title = on ? "Lock admin controls & clear session" : "Owner admin sign-in (Shift+A)";
        const icon = btn.querySelector("i");
        if (icon) {
          icon.className = on ? "fa-solid fa-lock-open" : "fa-solid fa-lock";
        }
      });
    }

    function isOwnerUnlocked() {
      return document.body.classList.contains("cc-admin-unlocked") && !!sessionStorage.getItem(SESSION_KEY);
    }

    function scrollToAdminBtns() {
      const btns = document.querySelector(".cc-admin-btns");
      if (btns && typeof window.scrollTo === "function") {
        const top = btns.getBoundingClientRect().top + window.scrollY - 90;
        window.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
      }
    }

    function runPostUnlockAction(action) {
      if (action === "add") {
        openAddModal();
      } else if (action === "manage") {
        setManageMode(true);
        scrollToAdminBtns();
      } else {
        scrollToAdminBtns();
      }
    }

    function openAuthModal(nextAction) {
      pendingAuthAction = nextAction || "scroll";
      if (!authBackdrop) {
        openAddModal();
        return;
      }
      hydrateToken(authToken);
      if (authStatus) {
        authStatus.textContent = "";
        authStatus.className = "cc-modal-status";
      }
      authBackdrop.classList.add("is-open");
      authBackdrop.setAttribute("aria-hidden", "false");
      if (authToken) setTimeout(function () { authToken.focus(); }, 40);
    }

    function closeAuthModal() {
      if (!authBackdrop) return;
      authBackdrop.classList.remove("is-open");
      authBackdrop.setAttribute("aria-hidden", "true");
    }

    async function verifyOwnerToken(token) {
      const resp = await fetch("https://api.github.com/repos/" + repo, {
        headers: {
          Authorization: "Bearer " + token,
          Accept: "application/vnd.github+json",
        },
      });
      if (resp.status === 401) {
        throw new Error("Invalid access token.");
      }
      if (!resp.ok) {
        throw new Error("Could not verify repository access (HTTP " + resp.status + ").");
      }
      const data = await resp.json();
      if (!data || !data.permissions || !data.permissions.push) {
        throw new Error("Access denied: this token does not have write permission on " + repo + ".");
      }
      return true;
    }

    function openAddModal() {
      editingTarget = null;
      resetFormDefaults();
      if (modalTitle) {
        modalTitle.textContent = adminType === "press" ? "Add Press Item" : "Add Research Highlight";
      }
      if (addSubmit) addSubmit.textContent = "Publish to GitHub";
      hydrateToken(addToken);
      addStatus.textContent = "";
      addStatus.className = "cc-modal-status";
      addBackdrop.classList.add("is-open");
      addBackdrop.setAttribute("aria-hidden", "false");
    }

    function openEditModal(el) {
      editingTarget = {
        el: el,
        title: el.dataset.title || "",
        url: el.dataset.url || "",
        date: el.dataset.date || "",
        group: el.dataset.group || "",
      };
      if (doiInput) doiInput.value = "";
      if (adminType === "press") {
        if (addForm.elements.group) addForm.elements.group.value = el.dataset.group || "";
        if (addForm.elements.category) addForm.elements.category.value = el.dataset.cat || "publishing";
        if (addForm.elements.title) addForm.elements.title.value = el.dataset.title || "";
        if (addForm.elements.url) addForm.elements.url.value = el.dataset.url || "";
        if (addForm.elements.source) addForm.elements.source.value = el.dataset.source || "";
        if (addForm.elements.note) addForm.elements.note.value = el.dataset.note || "";
      } else {
        if (addForm.elements.date) addForm.elements.date.value = el.dataset.date || "";
        if (addForm.elements.title) addForm.elements.title.value = el.dataset.title || "";
        if (addForm.elements.summary) addForm.elements.summary.value = el.dataset.summary || "";
        if (addForm.elements.image) addForm.elements.image.value = el.dataset.image || "";
        if (addForm.elements.icon) addForm.elements.icon.value = el.dataset.icon || "";
        if (addForm.elements.link1_label) addForm.elements.link1_label.value = el.dataset.link1Label || "";
        if (addForm.elements.link1_url) addForm.elements.link1_url.value = el.dataset.link1Url || "";
        if (addForm.elements.link2_label) addForm.elements.link2_label.value = el.dataset.link2Label || "";
        if (addForm.elements.link2_url) addForm.elements.link2_url.value = el.dataset.link2Url || "";
      }
      if (modalTitle) {
        modalTitle.textContent = adminType === "press" ? "Edit Press Item" : "Edit Research Highlight";
      }
      if (addSubmit) addSubmit.textContent = "Save Changes";
      hydrateToken(addToken);
      addStatus.textContent = "";
      addStatus.className = "cc-modal-status";
      addBackdrop.classList.add("is-open");
      addBackdrop.setAttribute("aria-hidden", "false");
    }

    function closeAddModal() {
      editingTarget = null;
      addBackdrop.classList.remove("is-open");
      addBackdrop.setAttribute("aria-hidden", "true");
    }

    function openRemoveModal() {
      if (!removeBackdrop) return;
      const selected = getSelectedItems();
      if (!selected.length) return;
      hydrateToken(removeToken);
      removeStatus.textContent = "";
      removeStatus.className = "cc-modal-status";
      removePreview.innerHTML = selected
        .map(function (s) { return "<li>" + escHtml(s.title) + "</li>"; })
        .join("");
      removeBackdrop.classList.add("is-open");
      removeBackdrop.setAttribute("aria-hidden", "false");
    }

    function closeRemoveModal() {
      if (!removeBackdrop) return;
      removeBackdrop.classList.remove("is-open");
      removeBackdrop.setAttribute("aria-hidden", "true");
    }

    function itemSelector() {
      return adminType === "press" ? "ul.cc-press-list > li" : ".cc-row";
    }

    function getSelectedItems() {
      if (!manageRoot) return [];
      return Array.from(manageRoot.querySelectorAll(itemSelector()))
        .filter(function (el) {
          const cb = el.querySelector(".cc-admin-check");
          return cb && cb.checked;
        })
        .map(function (el) {
          return {
            el: el,
            title: el.dataset.title || "",
            url: el.dataset.url || "",
            date: el.dataset.date || "",
          };
        });
    }

    function updateSelectionState() {
      if (!manageRoot || !manageCount || !manageRemoveBtn) return;
      let count = 0;
      manageRoot.querySelectorAll(itemSelector()).forEach(function (el) {
        const cb = el.querySelector(".cc-admin-check");
        const checked = !!(cb && cb.checked);
        el.classList.toggle("is-selected", checked);
        if (checked) count += 1;
      });
      manageCount.textContent = count + " selected";
      manageRemoveBtn.disabled = count === 0;
    }

    function setManageMode(on) {
      if (!manageRoot || !manageBar) return;
      manageRoot.classList.toggle("is-admin-mode", on);
      manageBar.classList.toggle("is-open", on);
      manageBar.setAttribute("aria-hidden", on ? "false" : "true");
      document.querySelectorAll("[data-admin-manage]").forEach(function (b) {
        b.classList.toggle("is-active", on);
      });
      if (!on) {
        manageRoot.querySelectorAll(".cc-admin-check").forEach(function (cb) { cb.checked = false; });
      }
      updateSelectionState();
    }

    unlockBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (isOwnerUnlocked()) {
          setAdminUnlocked(false);
        } else {
          openAuthModal("scroll");
        }
      });
    });

    if (authBackdrop) {
      document.querySelectorAll("[data-auth-close]").forEach(function (btn) {
        btn.addEventListener("click", closeAuthModal);
      });
      authBackdrop.addEventListener("click", function (e) {
        if (e.target === authBackdrop) closeAuthModal();
      });
    }

    if (authForm) {
      authForm.addEventListener("submit", async function (e) {
        e.preventDefault();
        const token = (authToken ? authToken.value : "").trim();
        if (!token) {
          setStatus(authStatus, "error", "Please enter your GitHub access token.");
          return;
        }
        if (authSubmit) authSubmit.disabled = true;
        setStatus(authStatus, "info", "Verifying owner write access with GitHub…");
        try {
          await verifyOwnerToken(token);
          sessionStorage.setItem(SESSION_KEY, token);
          setAdminUnlocked(true);
          closeAuthModal();
          runPostUnlockAction(pendingAuthAction);
        } catch (err) {
          setStatus(authStatus, "error", escHtml(err.message || String(err)));
        } finally {
          if (authSubmit) authSubmit.disabled = false;
        }
      });
    }

    document.querySelectorAll("[data-admin-open]").forEach(function (btn) {
      btn.addEventListener("click", openAddModal);
    });
    document.querySelectorAll("[data-admin-close]").forEach(function (btn) {
      btn.addEventListener("click", closeAddModal);
    });
    addBackdrop.addEventListener("click", function (e) {
      if (e.target === addBackdrop) closeAddModal();
    });

    document.querySelectorAll("[data-admin-manage]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const active = manageRoot && manageRoot.classList.contains("is-admin-mode");
        setManageMode(!active);
      });
    });

    if (manageRoot) {
      manageRoot.addEventListener("change", function (e) {
        if (e.target && e.target.classList.contains("cc-admin-check")) {
          updateSelectionState();
        }
      });
      manageRoot.addEventListener("click", function (e) {
        const editBtn = e.target && e.target.closest(".cc-edit-btn");
        if (!editBtn) return;
        const itemEl = editBtn.closest(itemSelector());
        if (itemEl) openEditModal(itemEl);
      });
    }

    if (manageSelectAll) {
      manageSelectAll.addEventListener("click", function () {
        manageRoot.querySelectorAll(itemSelector()).forEach(function (el) {
          if (el.classList.contains("cc-filter-hidden")) return;
          const cb = el.querySelector(".cc-admin-check");
          if (cb) cb.checked = true;
        });
        updateSelectionState();
      });
    }

    if (manageClear) {
      manageClear.addEventListener("click", function () {
        manageRoot.querySelectorAll(".cc-admin-check").forEach(function (cb) { cb.checked = false; });
        updateSelectionState();
      });
    }

    if (manageDoneBtn) {
      manageDoneBtn.addEventListener("click", function () { setManageMode(false); });
    }

    if (manageRemoveBtn) {
      manageRemoveBtn.addEventListener("click", openRemoveModal);
    }

    if (removeBackdrop) {
      document.querySelectorAll("[data-remove-close]").forEach(function (btn) {
        btn.addEventListener("click", closeRemoveModal);
      });
      removeBackdrop.addEventListener("click", function (e) {
        if (e.target === removeBackdrop) closeRemoveModal();
      });
    }

    // Keyboard shortcuts: Escape closes modals, Shift + A opens Owner Sign-In (or Add modal if already verified)
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        if (authBackdrop && authBackdrop.classList.contains("is-open")) closeAuthModal();
        if (addBackdrop.classList.contains("is-open")) closeAddModal();
        if (removeBackdrop && removeBackdrop.classList.contains("is-open")) closeRemoveModal();
        return;
      }
      const tag = (document.activeElement && document.activeElement.tagName) || "";
      if (e.shiftKey && (e.key === "A" || e.key === "a") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
        e.preventDefault();
        if (isOwnerUnlocked()) {
          openAddModal();
        } else {
          openAuthModal("add");
        }
      }
    });

    // URL flags & persisted tab unlock (strictly requires verified token in sessionStorage)
    const hasVerifiedSession = sessionStorage.getItem(UI_UNLOCK_KEY) === "1" && !!sessionStorage.getItem(SESSION_KEY);
    if (hasVerifiedSession) {
      setAdminUnlocked(true);
    }
    const adminParam = new URLSearchParams(window.location.search).get("admin");
    if (adminParam === "1") {
      if (hasVerifiedSession) setManageMode(true);
      else openAuthModal("manage");
    } else if (adminParam === "add") {
      if (hasVerifiedSession) openAddModal();
      else openAuthModal("add");
    }

    function setStatus(el, kind, htmlMsg) {
      el.className = "cc-modal-status is-" + kind;
      el.innerHTML = htmlMsg;
    }

    // Crossref DOI Auto-fill
    async function fetchDoiMetadata() {
      if (!doiInput || !doiBtn) return;
      const raw = doiInput.value.trim();
      const doi = raw.replace(/^doi:\s*/i, "").replace(/^https?:\/\/(dx\.)?doi\.org\//i, "").trim();
      if (!doi) {
        setStatus(addStatus, "info", "Paste a DOI first (e.g. 10.1063/5.0323571).");
        return;
      }
      doiBtn.disabled = true;
      setStatus(addStatus, "info", "Fetching metadata from Crossref…");
      try {
        const resp = await fetch("https://api.crossref.org/works/" + encodeURIComponent(doi));
        if (!resp.ok) throw new Error("DOI not found on Crossref (HTTP " + resp.status + ").");
        const data = await resp.json();
        const msg = data && data.message ? data.message : {};
        const title = stripTags((msg.title && msg.title[0]) || "");
        const fullJournal = stripTags((msg["container-title"] && msg["container-title"][0]) || msg.publisher || "");
        const shortJournal = stripTags((msg["short-container-title"] && msg["short-container-title"][0]) || fullJournal);
        const dateParts =
          (msg.published && msg.published["date-parts"] && msg.published["date-parts"][0]) ||
          (msg["published-print"] && msg["published-print"]["date-parts"] && msg["published-print"]["date-parts"][0]) ||
          (msg["published-online"] && msg["published-online"]["date-parts"] && msg["published-online"]["date-parts"][0]) ||
          (msg.issued && msg.issued["date-parts"] && msg.issued["date-parts"][0]) ||
          [];
        const year = dateParts[0] ? String(dateParts[0]) : "";
        const monthIdx = dateParts[1] ? Number(dateParts[1]) - 1 : -1;
        const dateStr = (monthIdx >= 0 && MONTHS[monthIdx] ? MONTHS[monthIdx] + " " : "") + year;
        const doiUrl = "https://doi.org/" + doi;

        if (adminType === "press") {
          if (title && addForm.elements.title) addForm.elements.title.value = title;
          if (addForm.elements.url) addForm.elements.url.value = doiUrl;
          if (fullJournal && addForm.elements.source) addForm.elements.source.value = fullJournal;
          if (year && addForm.elements.group) addForm.elements.group.value = year;
        } else {
          if (title && addForm.elements.title) addForm.elements.title.value = title;
          if (dateStr && addForm.elements.date) addForm.elements.date.value = dateStr;
          if (addForm.elements.link1_label) {
            addForm.elements.link1_label.value = shortJournal ? (year ? shortJournal + " (" + year + ")" : shortJournal) : "Article (DOI)";
          }
          if (addForm.elements.link1_url) addForm.elements.link1_url.value = doiUrl;
        }
        setStatus(addStatus, "success", "Auto-filled from Crossref — review fields before saving.");
      } catch (err) {
        setStatus(addStatus, "error", escHtml(err.message || String(err)));
      } finally {
        doiBtn.disabled = false;
      }
    }

    if (doiBtn) {
      doiBtn.addEventListener("click", fetchDoiMetadata);
    }
    if (doiInput) {
      doiInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
          e.preventDefault();
          fetchDoiMetadata();
        }
      });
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
      ];
      const image = (fd.get("image") || "").trim();
      const icon = (fd.get("icon") || "").trim();
      if (image) lines.push("  image: " + q(image));
      if (icon) lines.push("  icon: " + q(icon));
      lines.push("  summary: " + q(fd.get("summary")));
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

    function populatePressLi(li, fd, wasChecked) {
      const grp = (fd.get("group") || "").trim();
      const cat = fd.get("category");
      const title = (fd.get("title") || "").trim();
      const url = (fd.get("url") || "").trim();
      const source = (fd.get("source") || "").trim();
      const note = (fd.get("note") || "").trim();
      const meta = CATEGORY_META[cat] || { label: cat, icon: "fa-solid fa-bookmark" };

      li.dataset.group = grp;
      li.dataset.cat = cat;
      li.dataset.title = title;
      li.dataset.url = url;
      li.dataset.source = source;
      li.dataset.note = note;

      const iconHtml = meta.svg
        ? '<img class="cc-cat-svg" src="' + escHtml(meta.svg) + '" alt="" aria-hidden="true" width="16" height="12">'
        : '<i class="' + meta.icon + '"></i>';

      li.innerHTML =
        '<input type="checkbox" class="cc-admin-check" aria-label="Select ' + escHtml(title) + '"' + (wasChecked ? " checked" : "") + ">" +
        '<span class="cc-cat-icon" title="' + escHtml(meta.label) + '">' + iconHtml + "</span>" +
        '<a href="' + escHtml(url) + '" target="_blank" rel="noopener noreferrer">' + escHtml(title) + "</a>" +
        (source ? '<span class="cc-source">' + escHtml(source) + "</span>" : "") +
        '<button type="button" class="cc-edit-btn" title="Edit press item" aria-label="Edit ' + escHtml(title) + '"><i class="fa-solid fa-pen"></i></button>' +
        (note ? '<div class="cc-note">' + escHtml(note) + "</div>" : "");
    }

    function populateResearchRow(row, fd, wasChecked) {
      const date = (fd.get("date") || "").trim();
      const title = (fd.get("title") || "").trim();
      const summary = (fd.get("summary") || "").trim();
      const image = (fd.get("image") || "").trim();
      const icon = (fd.get("icon") || "").trim();
      const l1Label = (fd.get("link1_label") || "").trim();
      const l1Url = (fd.get("link1_url") || "").trim();
      const l2Label = (fd.get("link2_label") || "").trim();
      const l2Url = (fd.get("link2_url") || "").trim();

      row.dataset.date = date;
      row.dataset.title = title;
      row.dataset.summary = summary;
      row.dataset.image = image;
      row.dataset.icon = icon;
      row.dataset.link1Label = l1Label;
      row.dataset.link1Url = l1Url;
      row.dataset.link2Label = l2Label;
      row.dataset.link2Url = l2Url;

      const mediaHtml = image
        ? '<img src="' + escHtml(image) + '" alt="' + escHtml(title) + '" width="60" height="60" loading="lazy">'
        : '<i class="' + escHtml(icon || "fa-solid fa-atom") + '" aria-hidden="true"></i>';

      const linksHtml = [];
      if (l1Label && l1Url) {
        linksHtml.push('<a href="' + escHtml(l1Url) + '" target="_blank" rel="noopener noreferrer">' + escHtml(l1Label) + "</a>");
      }
      if (l2Label && l2Url) {
        linksHtml.push('<a href="' + escHtml(l2Url) + '" target="_blank" rel="noopener noreferrer">' + escHtml(l2Label) + "</a>");
      }

      row.innerHTML =
        '<div class="cc-date"><input type="checkbox" class="cc-admin-check" aria-label="Select ' + escHtml(title) + '"' + (wasChecked ? " checked" : "") + "><span>" + escHtml(date) + "</span></div>" +
        '<div class="cc-hl-media">' + mediaHtml + "</div>" +
        '<div class="cc-row-body">' +
        '<div class="cc-row-head"><h3>' + escHtml(title) + '</h3><button type="button" class="cc-edit-btn" title="Edit highlight" aria-label="Edit ' + escHtml(title) + '"><i class="fa-solid fa-pen"></i></button></div>' +
        "<p>" + escHtml(summary) + "</p>" +
        (linksHtml.length ? "<p>" + linksHtml.join(" · ") + "</p>" : "") +
        "</div>";
    }

    function ensurePressGroupUl(grp) {
      let ul = manageRoot.querySelector('ul.cc-press-list[data-group="' + CSS.escape(grp) + '"]');
      if (!ul) {
        const h2 = document.createElement("h2");
        h2.textContent = grp;
        ul = document.createElement("ul");
        ul.className = "cc-press-list";
        ul.dataset.group = grp;
        manageRoot.prepend(ul);
        manageRoot.prepend(h2);
      }
      return ul;
    }

    function cleanupEmptyPressUl(ul) {
      if (ul && ul.matches("ul.cc-press-list") && ul.children.length === 0) {
        const prevH2 = ul.previousElementSibling;
        if (prevH2 && prevH2.tagName === "H2") prevH2.remove();
        ul.remove();
      }
    }

    function prependToDom(fd) {
      if (!manageRoot) return;
      if (adminType === "press") {
        const grp = (fd.get("group") || "").trim();
        const ul = ensurePressGroupUl(grp);
        const li = document.createElement("li");
        populatePressLi(li, fd, false);
        ul.prepend(li);
        if (typeof window.ccRefreshPressCounts === "function") window.ccRefreshPressCounts();
      } else if (adminType === "research") {
        const row = document.createElement("div");
        row.className = "cc-row";
        populateResearchRow(row, fd, false);
        manageRoot.prepend(row);
      }
    }

    function updateDomItem(target, fd) {
      if (!target || !target.el) return;
      const cb = target.el.querySelector(".cc-admin-check");
      const wasChecked = !!(cb && cb.checked);
      if (adminType === "press") {
        const oldUl = target.el.parentElement;
        const nextGrp = (fd.get("group") || "").trim();
        populatePressLi(target.el, fd, wasChecked);
        if (nextGrp && oldUl && oldUl.dataset.group !== nextGrp) {
          const nextUl = ensurePressGroupUl(nextGrp);
          nextUl.prepend(target.el);
          cleanupEmptyPressUl(oldUl);
        }
        if (typeof window.ccRefreshPressCounts === "function") window.ccRefreshPressCounts();
      } else if (adminType === "research") {
        populateResearchRow(target.el, fd, wasChecked);
      }
    }

    async function commitFileUpdate(token, branch, commitMsg, transformFn) {
      const apiBase = "https://api.github.com/repos/" + repo + "/contents/" + filePath;
      const headers = {
        Authorization: "Bearer " + token,
        Accept: "application/vnd.github+json",
        "Content-Type": "application/json",
      };
      const getResp = await fetch(apiBase + "?ref=" + encodeURIComponent(branch), { headers: headers });
      if (getResp.status === 401 || getResp.status === 403) {
        throw new Error("Authentication failed. Verify your fine-grained GitHub token has Contents: Read & write permission.");
      }
      if (!getResp.ok) {
        throw new Error("Could not read " + filePath + " on branch '" + branch + "' (HTTP " + getResp.status + ").");
      }
      const fileData = await getResp.json();
      const currentContent = decodeBase64Utf8(fileData.content);
      const nextContent = transformFn(currentContent);

      const putResp = await fetch(apiBase, {
        method: "PUT",
        headers: headers,
        body: JSON.stringify({
          message: commitMsg,
          content: encodeBase64Utf8(nextContent),
          sha: fileData.sha,
          branch: branch,
        }),
      });
      if (!putResp.ok) {
        const errJson = await putResp.json().catch(function () { return {}; });
        throw new Error(errJson.message || "GitHub commit failed (HTTP " + putResp.status + ").");
      }
      return putResp.json();
    }

    // Handle Add / Edit form submit
    addForm.addEventListener("submit", async function (e) {
      e.preventDefault();
      const fd = new FormData(addForm);
      const token = (fd.get("password") || "").trim();
      const branch = fd.get("branch") || "al-folio";
      if (!token) {
        setStatus(addStatus, "error", "Please enter your GitHub access token.");
        return;
      }
      if (addRemember && addRemember.checked) sessionStorage.setItem(SESSION_KEY, token);
      else sessionStorage.removeItem(SESSION_KEY);

      const isEdit = !!editingTarget;
      const targetSnapshot = editingTarget;
      addSubmit.disabled = true;
      setStatus(addStatus, "info", (isEdit ? "Saving changes" : "Publishing") + " to branch '" + escHtml(branch) + "'…");

      try {
        const title = (fd.get("title") || "").trim();
        const verb = isEdit ? "Update" : "Add";
        const noun = adminType === "press" ? " press item: " : " research highlight: ";
        const commitMsg = verb + noun + title.slice(0, 72);

        const result = await commitFileUpdate(token, branch, commitMsg, function (currentContent) {
          if (adminType === "press") {
            const block = buildPressYamlBlock(fd);
            if (isEdit) {
              return replacePressItemInYaml(currentContent, targetSnapshot, block);
            }
            const marker = "\nitems:\n";
            const idx = currentContent.indexOf(marker);
            if (idx === -1) throw new Error("Could not locate 'items:' section in _data/press.yml.");
            const insertAt = idx + marker.length;
            return currentContent.slice(0, insertAt) + block + currentContent.slice(insertAt);
          }
          const block = buildResearchYamlBlock(fd);
          if (isEdit) {
            return replaceResearchItemInYaml(currentContent, targetSnapshot, block);
          }
          const firstEntry = currentContent.search(/^- /m);
          return firstEntry === -1
            ? currentContent.trimEnd() + "\n\n" + block
            : currentContent.slice(0, firstEntry) + block + currentContent.slice(firstEntry);
        });

        const commitUrl = result.commit && result.commit.html_url ? result.commit.html_url : "https://github.com/" + repo + "/actions";
        if (isEdit) {
          updateDomItem(targetSnapshot, fd);
          editingTarget = {
            el: targetSnapshot.el,
            title: (fd.get("title") || "").trim(),
            url: (fd.get("url") || "").trim(),
            date: (fd.get("date") || "").trim(),
            group: (fd.get("group") || "").trim(),
          };
        } else {
          prependToDom(fd);
          resetFormDefaults();
        }

        setStatus(
          addStatus,
          "success",
          (isEdit ? "Saved! " : "Published! ") +
          '<a href="' + escHtml(commitUrl) + '" target="_blank" rel="noopener noreferrer">View commit</a> · ' +
          '<a href="https://github.com/' + repo + '/actions" target="_blank" rel="noopener noreferrer">Track deploy (~1–2 min)</a>'
        );
      } catch (err) {
        setStatus(addStatus, "error", escHtml(err.message || String(err)));
      } finally {
        addSubmit.disabled = false;
      }
    });

    // Handle Remove form submit
    if (removeForm) {
      removeForm.addEventListener("submit", async function (e) {
        e.preventDefault();
        const selected = getSelectedItems();
        if (!selected.length) return;
        const fd = new FormData(removeForm);
        const token = (fd.get("password") || "").trim();
        const branch = fd.get("branch") || "al-folio";
        if (!token) {
          setStatus(removeStatus, "error", "Please enter your GitHub access token.");
          return;
        }
        if (removeRemember && removeRemember.checked) sessionStorage.setItem(SESSION_KEY, token);
        else sessionStorage.removeItem(SESSION_KEY);

        removeSubmit.disabled = true;
        setStatus(removeStatus, "info", "Removing " + selected.length + " item(s) on branch '" + escHtml(branch) + "'…");

        try {
          const commitMsg =
            "Remove " +
            selected.length +
            (adminType === "press" ? " press item(s)" : " research highlight(s)");

          const result = await commitFileUpdate(token, branch, commitMsg, function (currentContent) {
            const res =
              adminType === "press"
                ? removePressItemsFromYaml(currentContent, selected)
                : removeResearchItemsFromYaml(currentContent, selected);
            return res.content;
          });

          selected.forEach(function (s) {
            const parentUl = s.el.parentElement;
            s.el.remove();
            if (adminType === "press") cleanupEmptyPressUl(parentUl);
          });
          if (typeof window.ccRefreshPressCounts === "function") window.ccRefreshPressCounts();
          updateSelectionState();

          const commitUrl = result.commit && result.commit.html_url ? result.commit.html_url : "https://github.com/" + repo + "/actions";
          setStatus(
            removeStatus,
            "success",
            'Removed ' + selected.length + ' item(s)! <a href="' + escHtml(commitUrl) + '" target="_blank" rel="noopener noreferrer">View commit</a> · ' +
            '<a href="https://github.com/' + repo + '/actions" target="_blank" rel="noopener noreferrer">Track deploy (~1–2 min)</a>'
          );
          removePreview.innerHTML = "";
        } catch (err) {
          setStatus(removeStatus, "error", escHtml(err.message || String(err)));
        } finally {
          removeSubmit.disabled = false;
        }
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initSiteAdmin);
  } else {
    initSiteAdmin();
  }
})();
