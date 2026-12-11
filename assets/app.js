// IELTSスコアラボ 共通スクリプト（外部ライブラリなし）
(function () {
  "use strict";

  // 素点(40問中)→バンドの目安。[最低素点, バンド]。試験回ごとに少し変わる。
  var TABLES = {
    listening: [[39, 9], [37, 8.5], [35, 8], [32, 7.5], [30, 7], [26, 6.5], [23, 6], [18, 5.5], [16, 5], [13, 4.5], [10, 4]],
    academic: [[39, 9], [37, 8.5], [35, 8], [32, 7.5], [30, 7], [26, 6.5], [23, 6], [18, 5.5], [16, 5], [13, 4.5], [11, 4]],
    general: [[40, 9], [39, 8.5], [37, 8], [36, 7.5], [34, 7], [32, 6.5], [30, 6], [27, 5.5], [23, 5], [19, 4.5], [15, 4]]
  };

  function rawToBand(table, raw) {
    var t = TABLES[table];
    for (var i = 0; i < t.length; i++) if (raw >= t[i][0]) return t[i][1];
    return null; // 目安表の範囲外（4.0未満）
  }
  function bandToMinRaw(table, band) {
    var t = TABLES[table];
    for (var i = t.length - 1; i >= 0; i--) if (t[i][1] >= band) return t[i][0];
    return null;
  }
  // 平均を0.5刻みに。.25は切り上げて.5、.75は切り上げて次の整数（IELTS公式の説明どおり）
  function overall(bands) {
    var sum = 0;
    for (var i = 0; i < bands.length; i++) sum += bands[i];
    var avg = sum / bands.length;
    return { avg: avg, band: Math.round(avg * 2) / 2 };
  }
  function fmt(b) { return b == null ? "-" : b.toFixed(1); }
  function $(id) { return document.getElementById(id); }
  function bandOptions(sel, min, def) {
    for (var b = 9; b >= min; b -= 0.5) {
      var o = document.createElement("option");
      o.value = b; o.textContent = b.toFixed(1);
      if (b === def) o.selected = true;
      sel.appendChild(o);
    }
  }
  window.IELTS = { TABLES: TABLES, rawToBand: rawToBand, bandToMinRaw: bandToMinRaw, overall: overall };

  // ---------- バンドスコア計算 ----------
  function initCalc() {
    ["wBand", "sBand"].forEach(function (id) { bandOptions($(id), 0, 6); });
    ["lBand", "rBand"].forEach(function (id) { bandOptions($(id), 0, 6); });
    function sectionBand(prefix, table) {
      var mode = $(prefix + "Mode").value;
      if (mode === "band") return { band: parseFloat($(prefix + "Band").value) };
      var v = $(prefix + "Raw").value;
      if (v === "") return { err: "素点を入れてください" };
      var raw = parseInt(v, 10);
      if (isNaN(raw) || raw < 0 || raw > 40) return { err: "素点は0〜40で入れてください" };
      var b = rawToBand(table, raw);
      if (b == null) return { err: "素点" + raw + "は目安表の範囲外（4.0未満）です。バンドで入力してください" };
      return { band: b, raw: raw };
    }
    function toggle(prefix) {
      var raw = $(prefix + "Mode").value === "raw";
      $(prefix + "Raw").style.display = raw ? "" : "none";
      $(prefix + "Band").style.display = raw ? "none" : "";
    }
    function calc() {
      toggle("l"); toggle("r");
      var rTable = $("rType").value;
      var L = sectionBand("l", "listening"), R = sectionBand("r", rTable);
      var W = parseFloat($("wBand").value), S = parseFloat($("sBand").value);
      var out = $("calcOut");
      if (L.err || R.err) { out.innerHTML = '<p class="warn">' + (L.err ? "リスニング: " + L.err : "リーディング: " + R.err) + "</p>"; return; }
      var o = overall([L.band, R.band, W, S]);
      out.innerHTML =
        '<div class="small">オーバーオール（目安）</div><div class="big">' + fmt(o.band) + "</div>" +
        '<table><tr><th>リスニング</th><th>リーディング</th><th>ライティング</th><th>スピーキング</th><th>平均</th></tr>' +
        "<tr><td>" + fmt(L.band) + (L.raw != null ? "<br><span class=small>" + L.raw + "/40</span>" : "") + "</td><td>" + fmt(R.band) +
        (R.raw != null ? "<br><span class=small>" + R.raw + "/40</span>" : "") + "</td><td>" + fmt(W) + "</td><td>" + fmt(S) + "</td><td>" + o.avg.toFixed(3) + "</td></tr></table>" +
        '<p class="small">平均 ' + o.avg.toFixed(3) + " を0.5刻みに丸めて " + fmt(o.band) + "。素点からの換算は公式が示す平均的な目安で、本番の回によって少し前後します。</p>";
    }
    ["lMode", "rMode", "lRaw", "rRaw", "lBand", "rBand", "wBand", "sBand", "rType"].forEach(function (id) {
      $(id).addEventListener("input", calc); $(id).addEventListener("change", calc);
    });
    calc();
  }

  // ---------- 目標スコア逆算 ----------
  function initTarget() {
    bandOptions($("tTarget"), 4, 7); bandOptions($("tW"), 3, 6); bandOptions($("tS"), 3, 6);
    function calc() {
      var T = parseFloat($("tTarget").value), W = parseFloat($("tW").value), S = parseFloat($("tS").value);
      var rTable = $("tType").value;
      var need = 4 * (T - 0.25) - W - S; // L+R がこの値以上なら目標に届く
      var out = $("targetOut");
      if (need > 18) { out.innerHTML = '<p class="warn">ライティングとスピーキングがこのスコアだと、リスニングとリーディングが満点でも ' + fmt(T) + " に届きません。W/Sの見込みを上げて試してください。</p>"; return; }
      var needc = Math.max(need, 8), rows = "";
      for (var l = 9; l >= 4; l -= 0.5) {
        var r = Math.max(4, Math.ceil((needc - l) * 2) / 2);
        if (r > 9 || l + r > needc + 0.5) continue; // 合計が最小に近い組み合わせだけ
        var lr = bandToMinRaw("listening", l), rr = bandToMinRaw(rTable, r);
        rows += "<tr><td>" + fmt(l) + "</td><td>" + lr + "/40</td><td>" + fmt(r) + "</td><td>" + rr + "/40</td></tr>";
      }
      var avgMin = Math.max(need / 2, 4);
      out.innerHTML =
        '<p>オーバーオール <strong>' + fmt(T) + "</strong> には、4技能の平均が <strong>" + (T - 0.25).toFixed(2) +
        "</strong> 以上あれば届きます（.25は切り上げのため）。リスニングとリーディングの合計で <strong>" + Math.max(need, 8).toFixed(1) + "</strong> 以上が目安です。</p>" +
        "<table><tr><th>リスニング</th><th>必要な正解数</th><th>リーディング</th><th>必要な正解数</th></tr>" + rows + "</table>" +
        '<p class="small">片方あたり平均 ' + (Math.ceil(avgMin * 2) / 2).toFixed(1) + " 前後。正解数は公式の平均的な目安で、本番の回によって少し前後します。</p>";
    }
    ["tTarget", "tW", "tS", "tType"].forEach(function (id) { $(id).addEventListener("change", calc); });
    calc();
  }

  // ---------- タイマー共通 ----------
  function beep() {
    try {
      var C = window.AudioContext || window.webkitAudioContext; if (!C) return;
      var ctx = new C(), o = ctx.createOscillator(), g = ctx.createGain();
      o.connect(g); g.connect(ctx.destination); o.frequency.value = 880; g.gain.value = 0.15;
      o.start(); o.stop(ctx.currentTime + 0.4);
    } catch (e) {}
  }
  function mmss(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); }

  // ---------- ライティング語数カウンター ----------
  function countWords(text) {
    var m = text.match(/[A-Za-z0-9]+(?:['’\-][A-Za-z0-9]+)*/g);
    return m ? m.length : 0;
  }
  window.IELTS.countWords = countWords;
  function initWriting() {
    var ta = $("wText"), task = $("wTask"), KEY = "ieltslab_writing_";
    var left = 0, timer = null;
    function goal() { return task.value === "1" ? 150 : 250; }
    function mins() { return task.value === "1" ? 20 : 40; }
    function load() { ta.value = localStorage.getItem(KEY + task.value) || ""; update(); resetT(); }
    function update() {
      var n = countWords(ta.value), g = goal();
      localStorage.setItem(KEY + task.value, ta.value);
      var sentences = (ta.value.match(/[.!?](\s|$)/g) || []).length;
      var paras = ta.value.split(/\n\s*\n/).filter(function (p) { return p.trim(); }).length;
      $("wCount").textContent = n;
      $("wGoal").textContent = g;
      $("wMsg").innerHTML = n >= g ? '<span style="color:var(--accent2)">最低語数 ' + g + " 語をクリア</span>" : "あと <strong>" + (g - n) + "</strong> 語で最低語数";
      $("wMeta").textContent = "文の数 " + sentences + " ／ 段落 " + paras;
    }
    function draw() { $("wTimer").textContent = mmss(left); }
    function resetT() { clearInterval(timer); timer = null; left = mins() * 60; draw(); $("wStart").textContent = "スタート"; }
    $("wStart").onclick = function () {
      if (timer) { clearInterval(timer); timer = null; this.textContent = "再開"; return; }
      this.textContent = "一時停止";
      var end = Date.now() + left * 1000;
      timer = setInterval(function () {
        left = (end - Date.now()) / 1000; draw();
        if (left <= 0) { clearInterval(timer); timer = null; beep(); $("wStart").textContent = "スタート"; left = 0; draw(); }
      }, 250);
    };
    $("wReset").onclick = resetT;
    $("wClear").onclick = function () { if (confirm("入力した文章を消しますか？")) { ta.value = ""; update(); } };
    ta.addEventListener("input", update);
    task.addEventListener("change", load);
    load();
  }

  // ---------- スピーキング Part 2 タイマー ----------
  var CUES = [
    "Describe a book you enjoyed reading.|what the book was / when you read it / what it was about / and explain why you enjoyed it",
    "Describe a place in your town that you like to visit.|where it is / how often you go there / what you do there / and explain why you like it",
    "Describe a skill you learned as an adult.|what the skill is / how you learned it / how long it took / and explain how it has helped you",
    "Describe a time you helped someone.|who you helped / what the situation was / what you did / and explain how you felt afterwards",
    "Describe a piece of technology you use every day.|what it is / when you started using it / what you use it for / and explain why it is important to you",
    "Describe a trip you would like to take in the future.|where you would go / who you would go with / what you would do there / and explain why you want to take this trip",
    "Describe a person who has influenced you.|who the person is / how you know them / what they did / and explain why they influenced you",
    "Describe a meal you remember well.|where you had it / who you were with / what you ate / and explain why you remember it",
    "Describe a goal you are working towards.|what the goal is / when you set it / what you are doing to reach it / and explain why it matters to you",
    "Describe a time you changed your mind about something.|what it was about / what you thought before / what made you change / and explain how you felt about the change",
    "Describe a public event you attended.|what the event was / where it took place / who you went with / and explain what you enjoyed about it",
    "Describe a useful website or app.|what it is / how you found it / what you use it for / and explain why it is useful",
    "Describe a quiet place you like.|where it is / how you found it / what you do there / and explain why you like being there",
    "Describe a time you were very busy.|when it was / why you were busy / how you managed your time / and explain how you felt",
    "Describe an old object your family keeps.|what it is / where it came from / how long your family has had it / and explain why it is special",
    "Describe a lesson you learned from a mistake.|what the mistake was / when it happened / what you learned / and explain how it changed you",
    "Describe a sport or activity you would like to try.|what it is / where you could do it / what you would need / and explain why you want to try it",
    "Describe a piece of good news you received.|what the news was / who told you / how you reacted / and explain why it was good news",
    "Describe a teacher you remember.|who the teacher was / what subject they taught / what they were like / and explain why you remember them",
    "Describe a change you would like to see in your city.|what the change is / why it is needed / how it could happen / and explain how it would affect people"
  ];
  function initSpeaking() {
    var phase = "idle", left = 0, timer = null, end = 0;
    function pick() {
      var c = CUES[Math.floor(Math.random() * CUES.length)].split("|");
      $("cueTitle").textContent = c[0];
      $("cuePoints").innerHTML = "You should say:<br>" + c[1].split(" / ").map(function (x) { return "・" + x; }).join("<br>");
    }
    function draw() {
      $("sTimer").textContent = mmss(left);
      $("sPhase").textContent = phase === "prep" ? "準備（メモを取る）" : phase === "talk" ? "話す" : phase === "done" ? "終了" : "待機中";
    }
    function stop() { clearInterval(timer); timer = null; }
    function run(p, secs, next) {
      phase = p; left = secs; end = Date.now() + secs * 1000; draw(); stop();
      timer = setInterval(function () {
        left = (end - Date.now()) / 1000; draw();
        if (left <= 0) { stop(); beep(); next(); }
      }, 200);
    }
    $("sStart").onclick = function () {
      var talk = parseInt($("sTalk").value, 10);
      run("prep", 60, function () { run("talk", talk, function () { phase = "done"; left = 0; draw(); }); });
    };
    $("sSkip").onclick = function () { if (phase === "prep") { stop(); var talk = parseInt($("sTalk").value, 10); run("talk", talk, function () { phase = "done"; left = 0; draw(); }); } };
    $("sReset").onclick = function () { stop(); phase = "idle"; left = 60; draw(); };
    $("sNew").onclick = pick;
    pick(); left = 60; draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var p = document.body.getAttribute("data-page");
    if (p === "calc") initCalc();
    if (p === "target") initTarget();
    if (p === "writing") initWriting();
    if (p === "speaking") initSpeaking();
  });
})();
