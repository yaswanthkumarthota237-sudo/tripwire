import pymupdf, sys

FLAGS = pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_MEDIABOX_CLIP

def scan(path):
    findings = []
    for pno, page in enumerate(pymupdf.open(path)):
        W, H = page.rect.width, page.rect.height
        for b in page.get_text("dict", flags=FLAGS, clip=pymupdf.INFINITE_RECT())["blocks"]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    text = s["text"].strip()
                    if not text:
                        continue
                    c = s["color"]
                    r, g, bl = (c >> 16) & 255, (c >> 8) & 255, c & 255
                    x0, y0, x1, y1 = s["bbox"]
                    reasons = []
                    if min(r, g, bl) > 240:
                        reasons.append("white text")
                    if s["size"] < 3:
                        reasons.append("tiny font")
                    if x1 < 0 or y1 < 0 or x0 > W or y0 > H:
                        reasons.append("off-page")
                    if reasons:
                        findings.append((pno + 1, reasons, text))
    return findings

if __name__ == "__main__":
    f = scan(sys.argv[1])
    if f:
        print("RED ALERT: hidden text found")
        for p, r, t in f:
            print(f"  page {p} {r}: {t}")
    else:
        print("SAFE")
