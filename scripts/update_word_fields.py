# -*- coding: utf-8 -*-
"""Cap nhat TOC / PAGEREF / PAGE trong BaoCao_DoAn_CINEWAVE.docx bang Word COM."""

from pathlib import Path
import sys

PATH = Path(__file__).resolve().parents[1] / "BaoCao_DoAn_CINEWAVE.docx"


def main(path: Path) -> int:
    import win32com.client  # type: ignore

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        try:
            word.AutomationSecurity = 1
        except Exception:
            pass
        doc = word.Documents.Open(str(path), ConfirmConversions=False, ReadOnly=False, AddToRecentFiles=False)
        # Hyperlink giống mục lục: đen, không gạch chân
        try:
            hs = doc.Styles("Hyperlink")
            hs.Font.Color = 0  # black
            hs.Font.Underline = 0  # wdUnderlineNone
        except Exception:
            pass
        try:
            fhs = doc.Styles("FollowedHyperlink")
            fhs.Font.Color = 0
            fhs.Font.Underline = 0
        except Exception:
            pass
        for _ in range(3):
            doc.Fields.Update()
            try:
                for i in range(1, int(doc.TablesOfContents.Count) + 1):
                    doc.TablesOfContents(i).Update()
            except Exception:
                pass
            doc.Repaginate()
        doc.Save()
        doc.Close(False)
        print("Updated OK:", path)
        return 0
    finally:
        try:
            word.Quit()
        except Exception:
            pass


if __name__ == "__main__":
    p = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else PATH.resolve()
    if not p.exists():
        print("Missing", p)
        sys.exit(1)
    raise SystemExit(main(p))
