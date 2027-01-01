/* Progressive enhancement only; all publication content exists in static HTML. */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var toast = document.createElement("div");
    toast.className = "toast";
    toast.setAttribute("role", "status");
    toast.setAttribute("aria-live", "polite");
    document.body.appendChild(toast);

    var timer = null;
    function notify(msg) {
      toast.textContent = msg;
      toast.classList.add("on");
      if (timer) clearTimeout(timer);
      timer = setTimeout(function () { toast.classList.remove("on"); }, 2200);
    }

    function copyText(text, label) {
      function fallback() {
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.left = "-9999px";
        document.body.appendChild(ta);
        ta.select();
        try {
          document.execCommand("copy");
          notify(label + " copied.");
        } catch (e) {
          notify("Please copy manually.");
        }
        document.body.removeChild(ta);
      }
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(function () {
          notify(label + " copied.");
        }, fallback);
      } else {
        fallback();
      }
    }

    document.querySelectorAll("[data-copy-target]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var el = document.getElementById(btn.getAttribute("data-copy-target"));
        if (!el) return;
        copyText(el.textContent.trim(), btn.getAttribute("data-copy-label") || "Citation");
      });
    });

    document.querySelectorAll("[data-share-url]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var url = btn.getAttribute("data-share-url") || window.location.href;
        var title = btn.getAttribute("data-share-title") || document.title;
        if (navigator.share) {
          navigator.share({ title: title, url: url }).catch(function () {});
        } else {
          copyText(url, "Link");
        }
      });
    });

    document.querySelectorAll("[data-print]").forEach(function (btn) {
      btn.addEventListener("click", function () { window.print(); });
    });
  });
})();
