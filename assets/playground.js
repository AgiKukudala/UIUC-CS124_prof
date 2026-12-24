/* A blank editor with your own Java compiler. The code is remembered in this browser. */
(function () {
  "use strict";
  var S = window.CS124, KEY = "cs124:playground", saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) { /* use the default */ }
  S.runner(document.querySelector("[data-playground]"), {
    code: saved || "int doubled(int value) {\n  return value * 2;\n}\n\nSystem.out.println(doubled(62));\n",
    inputs: true, tall: true,
    onChange: function (t) { try { localStorage.setItem(KEY, t); } catch (e) { /* not saved */ } },
  });
  S.ready.then(function () {
    var p = document.querySelector("[data-flags]");
    p.textContent = S.compiler ? "Statements, methods and classes run as they are, with no main needed. A whole program works too. Compiled with " + S.compiler + "." :
      S.web ? "The web version cannot compile code. Run the site on your own Mac to use the compiler." :
      "Start the site with “Start CS124 Site.command” to run code here.";
  });
})();
