'use client';

import Editor, { OnMount } from '@monaco-editor/react';

interface CodeEditorProps {
    value: string;
    onChange: (value: string) => void;
    language?: string;
}

const PYTHON_BLOCK_PATTERN = /^\s*(?:for|while|if|with|try|def|class)\b.*:\s*(?:#.*)?$/;
const PYTHON_DEDENT_PATTERN = /^\s*(?:elif|else|except|finally)\b.*:\s*(?:#.*)?$/;

function getIndentation(line: string): string {
    return line.match(/^\s*/)?.[0] ?? '';
}

function removeOneIndent(level: string): string {
    return level.length >= 4 ? level.slice(0, -4) : '';
}

function lineIsPythonBlock(line: string): boolean {
    return PYTHON_BLOCK_PATTERN.test(line.trimStart());
}

function lineNeedsDedent(line: string): boolean {
    return PYTHON_DEDENT_PATTERN.test(line.trimStart());
}

export default function CodeEditor({
    value,
    onChange,
    language = 'python',
}: CodeEditorProps) {
    const handleMount: OnMount = (editor, monaco) => {
        monaco.editor.defineTheme('placement-os-dark', {
            base: 'vs-dark',
            inherit: true,
            rules: [
                { token: 'comment', foreground: '64748B', fontStyle: 'italic' },
                { token: 'keyword', foreground: 'C084FC' },
                { token: 'string', foreground: '86EFAC' },
                { token: 'number', foreground: 'FDE68A' },
                { token: 'type.identifier', foreground: '67E8F9' },
                { token: 'operator', foreground: 'F472B6' },
                { token: 'function', foreground: '7DD3FC' },
                { token: 'attribute.name', foreground: '93C5FD' },
            ],
            colors: {
                'editor.background': '#020617',
                'editor.foreground': '#E2E8F0',
                'editorLineNumber.foreground': '#475569',
                'editorLineNumber.activeForeground': '#A5B4FC',
                'editorCursor.foreground': '#818CF8',
                'editor.selectionBackground': '#3730A366',
                'editor.lineHighlightBackground': '#0F172A',
                'editorIndentGuide.background1': '#1E293B',
                'editorIndentGuide.activeBackground1': '#475569',
                'editorWidget.background': '#0F172A',
                'editorSuggestWidget.background': '#0F172A',
                'editorSuggestWidget.border': '#334155',
            },
        });

        monaco.editor.setTheme('placement-os-dark');

        monaco.languages.setLanguageConfiguration(language, {
            indentationRules: {
                increaseIndentPattern: /^.*:\s*(?:#.*)?$/,
                decreaseIndentPattern: /^\s*(?:elif|else|except|finally)\b.*:\s*(?:#.*)?$/,
            },
            brackets: [
                ['{', '}'],
                ['[', ']'],
                ['(', ')'],
            ],
            autoClosingPairs: [
                { open: '(', close: ')' },
                { open: '[', close: ']' },
                { open: '{', close: '}' },
                { open: '"', close: '"' },
                { open: "'", close: "'" },
            ],
            surroundingPairs: [
                ['(', ')'],
                ['[', ']'],
                ['{', '}'],
                ['"', '"'],
                ["'", "'"],
            ],
        });

        editor.onKeyDown((event) => {
            const model = editor.getModel();
            const position = editor.getPosition();

            if (!model || !position) {
                return;
            }

            if (event.keyCode === monaco.KeyCode.Tab) {
                event.preventDefault();

                if (event.shiftKey) {
                    const lineNumber = position.lineNumber;
                    const lineText = model.getLineContent(lineNumber);
                    const indentation = getIndentation(lineText);
                    const newIndent = removeOneIndent(indentation);
                    const replacementRange = {
                        startLineNumber: lineNumber,
                        startColumn: 1,
                        endLineNumber: lineNumber,
                        endColumn: indentation.length + 1,
                    };

                    model.pushEditOperations(
                        [],
                        [{
                            range: replacementRange,
                            text: newIndent,
                        }],
                        () => null,
                    );

                    editor.setPosition({
                        lineNumber,
                        column: Math.max(newIndent.length + 1, 1),
                    });
                    return;
                }

                const range = {
                    startLineNumber: position.lineNumber,
                    startColumn: position.column,
                    endLineNumber: position.lineNumber,
                    endColumn: position.column,
                };

                editor.executeEdits('python-tab-indent', [{ range, text: '    ' }]);
                editor.setPosition({
                    lineNumber: position.lineNumber,
                    column: position.column + 4,
                });
                return;
            }

            if (event.keyCode !== monaco.KeyCode.Enter) {
                return;
            }

            const currentLine = model.getLineContent(position.lineNumber);
            const trimmed = currentLine.trim();

            if (trimmed === '') {
                return;
            }

            if (lineNeedsDedent(currentLine)) {
                const currentIndent = getIndentation(currentLine);
                const dedentedIndent = removeOneIndent(currentIndent);
                const replacementRange = {
                    startLineNumber: position.lineNumber,
                    startColumn: 1,
                    endLineNumber: position.lineNumber,
                    endColumn: model.getLineMaxColumn(position.lineNumber),
                };
                const nextLineText = `\n${dedentedIndent}    `;

                model.pushEditOperations(
                    [],
                    [{
                        range: replacementRange,
                        text: `${dedentedIndent}${trimmed}`,
                    }, {
                        range: {
                            startLineNumber: position.lineNumber,
                            startColumn: model.getLineMaxColumn(position.lineNumber),
                            endLineNumber: position.lineNumber,
                            endColumn: model.getLineMaxColumn(position.lineNumber),
                        },
                        text: nextLineText,
                    }],
                    () => null,
                );

                event.preventDefault();
                event.stopPropagation();
                editor.setPosition({
                    lineNumber: position.lineNumber + 1,
                    column: dedentedIndent.length + 5,
                });
                return;
            }

            if (lineIsPythonBlock(currentLine)) {
                const currentIndent = getIndentation(currentLine);
                const newIndent = `${currentIndent}    `;
                const insertRange = {
                    startLineNumber: position.lineNumber,
                    startColumn: model.getLineMaxColumn(position.lineNumber),
                    endLineNumber: position.lineNumber,
                    endColumn: model.getLineMaxColumn(position.lineNumber),
                };

                model.pushEditOperations(
                    [],
                    [{
                        range: insertRange,
                        text: `\n${newIndent}`,
                    }],
                    () => null,
                );

                event.preventDefault();
                event.stopPropagation();
                editor.setPosition({
                    lineNumber: position.lineNumber + 1,
                    column: newIndent.length + 1,
                });
            }
        });

        editor.focus();
    };

    return (
        <div className="w-full h-full min-h-[420px]">
            <Editor
                height="420px"
                language={language}
                theme="placement-os-dark"
                value={value}
                onChange={(newValue) => onChange(newValue ?? '')}
                onMount={handleMount}
                options={{
                    fontSize: 15,
                    lineHeight: 24,
                    fontFamily: "'JetBrains Mono', 'Fira Code', Consolas, monospace",
                    lineNumbers: 'on',
                    minimap: { enabled: false },
                    automaticLayout: true,
                    tabSize: 4,
                    insertSpaces: true,
                    detectIndentation: false,
                    autoIndent: 'full',
                    formatOnType: true,
                    formatOnPaste: true,
                    autoClosingBrackets: 'always',
                    autoClosingQuotes: 'always',
                    matchBrackets: 'always',
                    bracketPairColorization: { enabled: true },
                    wordWrap: 'off',
                    scrollBeyondLastLine: false,
                    lineNumbersMinChars: 3,
                    renderWhitespace: 'selection',
                    glyphMargin: false,
                    folding: false,
                    padding: { top: 16, bottom: 16 },
                    quickSuggestions: true,
                    suggestOnTriggerCharacters: true,
                    smoothScrolling: true,
                    cursorBlinking: 'smooth',
                    scrollbar: {
                        verticalScrollbarSize: 8,
                        horizontalScrollbarSize: 8,
                    },
                }}
            />
        </div>
    );
}