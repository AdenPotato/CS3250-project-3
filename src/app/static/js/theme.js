/*
 * light and dark mode toggle (US11). loaded without defer in <head> so a saved choice is applied
 * to <html data-theme> before first paint; with no saved choice the os setting applies via css.
 * Authors: Aden Lytle
 */
(function () {
  "use strict";

  var STORAGE_KEY = "taskboard-theme";
  var THEMES = ["light", "dark"];
  var root = document.documentElement;
  var osDark = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;

  /** return the saved theme, or null when none is saved or storage is blocked. */
  function readSavedTheme() {
    try {
      var saved = window.localStorage.getItem(STORAGE_KEY);
      return THEMES.indexOf(saved) === -1 ? null : saved;
    } catch (err) {
      return null;
    }
  }

  /** save the theme; a blocked storage keeps the choice for this page only. */
  function saveTheme(theme) {
    try {
      window.localStorage.setItem(STORAGE_KEY, theme);
    } catch (err) {
      /* private mode or storage disabled - the switch still works on this page */
    }
  }

  /** the theme in effect now: the explicit choice, else the os setting. */
  function currentTheme() {
    var explicit = root.getAttribute("data-theme");
    if (THEMES.indexOf(explicit) !== -1) {
      return explicit;
    }
    return osDark && osDark.matches ? "dark" : "light";
  }

  /** keep the toggle's pressed state and label in step with the theme in effect. */
  function syncToggle() {
    var button = document.getElementById("theme-toggle");
    if (!button) {
      return;
    }
    var dark = currentTheme() === "dark";
    button.setAttribute("aria-pressed", dark ? "true" : "false");
    button.setAttribute("title", dark ? "Switch to light mode" : "Switch to dark mode");
  }

  /** flip between light and dark, apply it at once and remember it. */
  function toggleTheme() {
    var next = currentTheme() === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    saveTheme(next);
    syncToggle();
  }

  var saved = readSavedTheme();
  if (saved) {
    root.setAttribute("data-theme", saved);
  }

  document.addEventListener("DOMContentLoaded", function () {
    var button = document.getElementById("theme-toggle");
    if (button) {
      button.addEventListener("click", toggleTheme);
    }
    syncToggle();
  });

  if (osDark) {
    var onOsChange = function () {
      syncToggle();
    };
    if (osDark.addEventListener) {
      osDark.addEventListener("change", onOsChange);
    } else if (osDark.addListener) {
      osDark.addListener(onOsChange);
    }
  }
})();
