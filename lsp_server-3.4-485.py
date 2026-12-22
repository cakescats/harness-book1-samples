# minimal_lsp_server.py
from lsprotocol import types
from pygls.lsp.server import LanguageServer

server = LanguageServer("demo-lsp", "v0.1")


@server.feature(types.TEXT_DOCUMENT_DID_OPEN)
@server.feature(types.TEXT_DOCUMENT_DID_CHANGE)
def on_change(ls: LanguageServer, params):
    doc = ls.workspace.get_text_document(params.text_document.uri)
    diagnostics = []

    for i, line in enumerate(doc.lines):
        if "print(" in line:
            col = line.index("print(")
            diagnostics.append(types.Diagnostic(
                range=types.Range(
                    start=types.Position(line=i, character=col),
                    end=types.Position(line=i, character=col + 6),
                ),
                message="Используйте logger вместо print() в продакшене",
                severity=types.DiagnosticSeverity.Warning,
                source="demo-lsp",
            ))

    ls.text_document_publish_diagnostics(
        types.PublishDiagnosticsParams(uri=doc.uri, diagnostics=diagnostics)
    )


@server.feature(types.TEXT_DOCUMENT_HOVER)
def on_hover(ls: LanguageServer, params: types.HoverParams):
    return types.Hover(contents=types.MarkupContent(
        kind=types.MarkupKind.Markdown,
        value="**demo-lsp**: учебный языковой сервер",
    ))


if __name__ == "__main__":
    server.start_io()
