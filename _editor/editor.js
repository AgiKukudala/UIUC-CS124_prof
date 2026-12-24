import {EditorView, keymap, lineNumbers, highlightActiveLine, highlightActiveLineGutter, drawSelection, highlightSpecialChars} from "@codemirror/view";
import {EditorState, Compartment} from "@codemirror/state";
import {defaultKeymap, history, historyKeymap, indentWithTab} from "@codemirror/commands";
import {syntaxHighlighting, indentOnInput, bracketMatching, indentUnit} from "@codemirror/language";
import {closeBrackets, closeBracketsKeymap} from "@codemirror/autocomplete";
import {setDiagnostics, lintGutter} from "@codemirror/lint";
import {java} from "@codemirror/lang-java";
import {classHighlighter} from "@lezer/highlight";

window.CS124Editor = function ({parent, doc, lang, label, onRun, onChange}) {
  const isJava = lang === "java";
  const view = new EditorView({
    parent,
    state: EditorState.create({
      doc,
      extensions: [
        lineNumbers(), highlightActiveLineGutter(), highlightSpecialChars(), history(), drawSelection(),
        indentOnInput(), bracketMatching(), closeBrackets(), highlightActiveLine(), lintGutter(),
        syntaxHighlighting(classHighlighter),
        indentUnit.of("  "),
        EditorState.tabSize.of(2),
        isJava ? java() : [],
        EditorView.contentAttributes.of({"aria-label": label || "Code editor", spellcheck: "false", autocorrect: "off", autocapitalize: "off"}),
        keymap.of([
          {key: "Mod-Enter", run: () => { onRun && onRun(); return true; }},
          ...closeBracketsKeymap,
          indentWithTab,
          ...defaultKeymap, ...historyKeymap,
        ]),
        EditorView.updateListener.of(u => { if (u.docChanged && onChange) onChange(view.state.doc.toString()); }),
      ],
    }),
  });
  return {
    view,
    get: () => view.state.doc.toString(),
    set: text => view.dispatch({changes: {from: 0, to: view.state.doc.length, insert: text}}),
    focus: () => view.focus(),
    setErrors: list => {
      const n = view.state.doc.lines;
      const marks = list.filter(e => e.line >= 1 && e.line <= n).map(e => {
        const line = view.state.doc.line(e.line);
        const from = Math.min(line.from + Math.max(0, (e.col || 1) - 1), line.to);
        return {from, to: Math.max(from, Math.min(line.to, from + 1)), severity: e.severity, message: e.message};
      });
      view.dispatch(setDiagnostics(view.state, marks));
    },
  };
};
