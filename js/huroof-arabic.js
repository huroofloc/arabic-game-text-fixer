/*!
 * Arabic Game Text Fixer (JavaScript) 1.0.0
 * Copyright 2026 Huroof (https://huroofloc.com)
 * Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
 *
 * Joins Arabic letters (presentation forms) and orders each line for
 * engines that draw text left to right. Same behaviour as the Python version.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.HuroofArabic = factory();
}(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  // letter: [isolated, final, initial, medial] (0 = form does not exist)
  var F = {
    0x0621: [0xFE80, 0, 0, 0], 0x0622: [0xFE81, 0xFE82, 0, 0], 0x0623: [0xFE83, 0xFE84, 0, 0],
    0x0624: [0xFE85, 0xFE86, 0, 0], 0x0625: [0xFE87, 0xFE88, 0, 0], 0x0626: [0xFE89, 0xFE8A, 0xFE8B, 0xFE8C],
    0x0627: [0xFE8D, 0xFE8E, 0, 0], 0x0628: [0xFE8F, 0xFE90, 0xFE91, 0xFE92], 0x0629: [0xFE93, 0xFE94, 0, 0],
    0x062A: [0xFE95, 0xFE96, 0xFE97, 0xFE98], 0x062B: [0xFE99, 0xFE9A, 0xFE9B, 0xFE9C],
    0x062C: [0xFE9D, 0xFE9E, 0xFE9F, 0xFEA0], 0x062D: [0xFEA1, 0xFEA2, 0xFEA3, 0xFEA4],
    0x062E: [0xFEA5, 0xFEA6, 0xFEA7, 0xFEA8], 0x062F: [0xFEA9, 0xFEAA, 0, 0], 0x0630: [0xFEAB, 0xFEAC, 0, 0],
    0x0631: [0xFEAD, 0xFEAE, 0, 0], 0x0632: [0xFEAF, 0xFEB0, 0, 0], 0x0633: [0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4],
    0x0634: [0xFEB5, 0xFEB6, 0xFEB7, 0xFEB8], 0x0635: [0xFEB9, 0xFEBA, 0xFEBB, 0xFEBC],
    0x0636: [0xFEBD, 0xFEBE, 0xFEBF, 0xFEC0], 0x0637: [0xFEC1, 0xFEC2, 0xFEC3, 0xFEC4],
    0x0638: [0xFEC5, 0xFEC6, 0xFEC7, 0xFEC8], 0x0639: [0xFEC9, 0xFECA, 0xFECB, 0xFECC],
    0x063A: [0xFECD, 0xFECE, 0xFECF, 0xFED0], 0x0641: [0xFED1, 0xFED2, 0xFED3, 0xFED4],
    0x0642: [0xFED5, 0xFED6, 0xFED7, 0xFED8], 0x0643: [0xFED9, 0xFEDA, 0xFEDB, 0xFEDC],
    0x0644: [0xFEDD, 0xFEDE, 0xFEDF, 0xFEE0], 0x0645: [0xFEE1, 0xFEE2, 0xFEE3, 0xFEE4],
    0x0646: [0xFEE5, 0xFEE6, 0xFEE7, 0xFEE8], 0x0647: [0xFEE9, 0xFEEA, 0xFEEB, 0xFEEC],
    0x0648: [0xFEED, 0xFEEE, 0, 0], 0x0649: [0xFEEF, 0xFEF0, 0, 0], 0x064A: [0xFEF1, 0xFEF2, 0xFEF3, 0xFEF4],
    0x067E: [0xFB56, 0xFB57, 0xFB58, 0xFB59], 0x0686: [0xFB7A, 0xFB7B, 0xFB7C, 0xFB7D],
    0x0698: [0xFB8A, 0xFB8B, 0, 0], 0x06A9: [0xFB8E, 0xFB8F, 0xFB90, 0xFB91],
    0x06AF: [0xFB92, 0xFB93, 0xFB94, 0xFB95], 0x06CC: [0xFBFC, 0xFBFD, 0xFBFE, 0xFBFF]
  };
  var TATWEEL = 0x0640, LAM = 0x0644;
  var LAM_ALEF = { 0x0622: [0xFEF5, 0xFEF6], 0x0623: [0xFEF7, 0xFEF8], 0x0625: [0xFEF9, 0xFEFA], 0x0627: [0xFEFB, 0xFEFC] };
  var MIRROR = { "(": ")", ")": "(", "[": "]", "]": "[", "{": "}", "}": "{", "<": ">", ">": "<", "«": "»", "»": "«" };

  function isHarakah(c) { return (c >= 0x064B && c <= 0x065F) || c === 0x0670 || (c >= 0x06D6 && c <= 0x06ED); }
  function joins(c) { return (F[c] && F[c][1] !== 0) || c === TATWEEL; }
  function dual(c) { return (F[c] && F[c][2] !== 0) || c === TATWEEL; }
  function neighbor(cps, i, step) {
    var j = i + step;
    while (j >= 0 && j < cps.length && isHarakah(cps[j])) j += step;
    return (j >= 0 && j < cps.length) ? cps[j] : -1;
  }
  function toCps(s) { var a = []; for (var i = 0; i < s.length; i++) a.push(s.charCodeAt(i)); return a; }
  function fromCps(a) { var s = ""; for (var i = 0; i < a.length; i++) s += String.fromCharCode(a[i]); return s; }

  function shape(text, keepHarakat) {
    if (keepHarakat === undefined) keepHarakat = true;
    var t = toCps(text), out = [], i = 0, n = t.length;
    while (i < n) {
      var c = t[i];
      if (isHarakah(c)) { if (keepHarakat) out.push(c); i++; continue; }
      if (!F[c] && c !== TATWEEL) { out.push(c); i++; continue; }
      var joinPrev = dual(neighbor(t, i, -1)) && joins(c);
      if (c === LAM && i + 1 < n && LAM_ALEF[t[i + 1]]) {
        var la = LAM_ALEF[t[i + 1]]; out.push(joinPrev ? la[1] : la[0]); i += 2; continue;
      }
      if (c === TATWEEL) { out.push(c); i++; continue; }
      var joinNext = dual(c) && joins(neighbor(t, i, 1)), f = F[c];
      out.push(joinPrev && joinNext ? f[3] : joinPrev ? f[1] : joinNext ? f[2] : f[0]);
      i++;
    }
    return fromCps(out);
  }

  function isArabicLetter(c) {
    if ((c >= 0x0660 && c <= 0x0669) || (c >= 0x06F0 && c <= 0x06F9)) return false;
    return (c >= 0x0600 && c <= 0x06FF) || (c >= 0x0750 && c <= 0x077F) || (c >= 0x08A0 && c <= 0x08FF) ||
      (c >= 0xFB50 && c <= 0xFDFF) || (c >= 0xFE70 && c <= 0xFEFF);
  }
  var LETTER = /[\p{L}\p{Nd}]/u;
  function kind(ch) {
    var c = ch.charCodeAt(0);
    if (isArabicLetter(c)) return "R";
    return LETTER.test(ch) ? "L" : "N";
  }
  function hasRtl(text) { for (var i = 0; i < text.length; i++) if (isArabicLetter(text.charCodeAt(i))) return true; return false; }

  function reorderLine(line) {
    if (!hasRtl(line)) return line;
    var cl = [];
    for (var i = 0; i < line.length; i++) {
      var ch = line[i];
      if (cl.length && isHarakah(ch.charCodeAt(0))) cl[cl.length - 1] += ch; else cl.push(ch);
    }
    var kinds = cl.map(function (c) { return kind(c[0]); }), res = kinds.slice();
    for (var k = 0; k < kinds.length; k++) {
      if (kinds[k] !== "N") continue;
      var before = "R", after = "R", j;
      for (j = k - 1; j >= 0; j--) if (kinds[j] !== "N") { before = kinds[j]; break; }
      for (j = k + 1; j < kinds.length; j++) if (kinds[j] !== "N") { after = kinds[j]; break; }
      res[k] = (before === "L" && after === "L") ? "L" : "R";
    }
    var runs = [];
    for (var m = 0; m < cl.length; m++) {
      if (runs.length && runs[runs.length - 1].k === res[m]) runs[runs.length - 1].items.push(cl[m]);
      else runs.push({ k: res[m], items: [cl[m]] });
    }
    var out = "";
    for (var r = runs.length - 1; r >= 0; r--) {
      var it = runs[r].items;
      if (runs[r].k === "R") {
        for (var q = it.length - 1; q >= 0; q--) {
          var s = it[q], o = "";
          for (var z = 0; z < s.length; z++) o += MIRROR[s[z]] || s[z];
          out += o;
        }
      } else out += it.join("");
    }
    return out;
  }

  function fix(text, keepHarakat) {
    return text.split("\n").map(function (l) { return reorderLine(shape(l, keepHarakat)); }).join("\n");
  }

  function wrap(text, width) {
    return text.split("\n").map(function (p) {
      var words = p.split(/\s+/).filter(Boolean), lines = [], cur = "";
      words.forEach(function (w) {
        if (!cur) cur = w;
        else if ((cur + " " + w).length <= width) cur += " " + w;
        else { lines.push(cur); cur = w; }
      });
      if (cur || !lines.length) lines.push(cur);
      return lines.join("\n");
    }).join("\n");
  }

  return { fix: fix, shape: shape, reorderLine: reorderLine, wrap: wrap, hasRtl: hasRtl, version: "1.0.0" };
}));
