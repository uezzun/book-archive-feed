#!/usr/bin/env python3
"""Independent publisher; does not alter ChatGPT automations."""
import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from fpdf import FPDF
from openai import OpenAI

ROOT = Path(__file__).resolve().parent
FEED = ROOT / "feed/archive.json"
PDFS = ROOT / "feed/pdf"
FONT = ROOT / "Pretendard-Regular.otf"
FONT_URL = "https://raw.githubusercontent.com/orioncactus/pretendard/main/packages/pretendard/dist/public/static/Pretendard-Regular.otf"
BASE = "https://raw.githubusercontent.com/uezzun/book-archive-feed/main/publisher/feed/"
TODAY = datetime.now(ZoneInfo("Asia/Seoul")).date()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")
INTERESTS = "35mm 도자 도판, 유약 표면의 우연성, AI 유사도 배열, 펜플로터 잉크 번짐, 조이트로프, 생성 시스템"

def txt(v, name, length=5):
    if not isinstance(v, str) or len(v.strip()) < length:
        raise ValueError(f"{name}: 내용 부족")
    return v.strip()

def url(v, name):
    if not isinstance(v, str) or urlsplit(v).scheme != "https" or not urlsplit(v).netloc:
        raise ValueError(f"{name}: 검증 가능한 HTTPS 원문 주소 필요")
    return v

def sections(raw, name, count):
    if not isinstance(raw, list) or len(raw) < count:
        raise ValueError(f"{name}: 섹션 부족")
    return [{"title": txt(s.get("title"), name + ".title", 2),
             "body": txt(s.get("body"), name + ".body", 80)} for s in raw]

def ask(prompt):
    response = OpenAI().responses.create(
        model=MODEL, tools=[{"type": "web_search"}],
        input=prompt + "\nJSON 객체 하나만 출력. 마크다운 코드블록 금지.",
        max_output_tokens=10500)
    if not any(getattr(o, "type", "") == "web_search_call" for o in response.output):
        raise ValueError("웹 검색이 수행되지 않아 발행 중단")
    raw = response.output_text.strip()
    if raw.startswith(chr(96) * 3):
        raw = raw.split("\n", 1)[1].rsplit(chr(96) * 3, 1)[0]
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError("유효한 JSON이 아니어서 발행 중단") from e

def font():
    if not FONT.exists():
        with urllib.request.urlopen(FONT_URL, timeout=30) as response:
            data = response.read(6_000_000)
        if data[:4] != b"OTTO" or len(data) < 100_000:
            raise ValueError("Pretendard 파일 검증 실패")
        FONT.write_bytes(data)
    return FONT

def book_pdf(book, item_id):
    PDFS.mkdir(parents=True, exist_ok=True)
    output = PDFS / (item_id + ".pdf")
    if output.exists():
        return output
    pdf = FPDF(unit="mm", format=(110, 190))
    pdf.set_margins(10, 12, 10)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_font("Pretendard", fname=str(font()))
    # The model sometimes returns Markdown citations with very long URLs.
    # Print a short reference in the text and keep the full URL as a clickable
    # entry on the sources page. Long unbroken URLs previously made orphan pages.
    references = {book["source"]: 1}
    def pdf_text(value):
        def cite(match):
            address = match.group(2)
            if address not in references:
                references[address] = len(references) + 1
            return f"(출처 {references[address]})"
        return re.sub(r"\[([^]]+)\]\((https://[^\s)]+)\)", cite, value)
    def page(label):
        pdf.add_page()
        pdf.set_fill_color(54, 51, 50)
        pdf.rect(0, 0, 110, 190, style="F")
        pdf.set_text_color(162, 161, 149)
        pdf.set_font("Pretendard", size=9)
        pdf.cell(0, 7, label)
        pdf.ln(13)
        pdf.set_text_color(212, 210, 198)
    def line(value, size=12, height=7):
        pdf.set_font("Pretendard", size=size)
        pdf.multi_cell(0, height, value, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)
    page(book["date"])
    line(book["title"], 21, 10)
    line(book["author"], 12)
    line(pdf_text(book["summary"]), 14, 8)
    page("목차")
    for i, s in enumerate(book["sections"], 1):
        line(f"{i:02d}  {s['title']}", 11)
    for i, s in enumerate(book["sections"], 1):
        page(f"{i:02d}  /  {book['date']}")
        line(s["title"], 18, 9)
        line(pdf_text(s["body"]), 12, 7.5)
        if i == 1 and pdf.get_y() < 125:
            for label in book.get("diagram_labels", [])[:4]:
                pdf.set_draw_color(162, 161, 149)
                y = pdf.get_y()
                pdf.rect(12, y, 86, 13)
                pdf.set_xy(16, y + 2)
                line(label, 10, 5)
    page("출처")
    line("아래 출처 이름을 누르면 원문이 열립니다.", 11)
    for address, number in references.items():
        if pdf.get_y() > 167:
            page("출처 · 계속")
        domain = urlsplit(address).netloc.removeprefix("www.")
        pdf.set_font("Pretendard", size=10)
        pdf.cell(0, 8, f"{number:02d}  {domain}  ↗", link=address)
        pdf.ln(9)
    line("확인 범위와 추론은 해설 본문에 표시했습니다.", 10)
    pdf.output(str(output))
    return output

def book():
    raw = ask(
        f"한국 날짜 {TODAY}. {INTERESTS}를 연구하는 작가를 위한 현대미술 이론서 심층 해설. "
        "Tim Ingold Making과 Lev Manovich The Language of New Media는 최근에 다뤘으니 제외. "
        "실제 서지·출판사/저자 출처를 웹에서 확인. 왜 골랐는지, 검증한 장과 범위, 목차별 내용, "
        "현대미술 사례, 비판, 도자 작업 연결, 전체 요약을 정확하게. 확인하지 않은 부분은 명시. "
        'JSON {"title":"","author":"","summary":"","source":"출판사/저자 공식 HTTPS URL",'
        '"sections":[{"title":"","body":"한국어 200자 이상"}],'
        '"diagram_labels":["과정 1","과정 2","과정 3"]}. 섹션 6~10개.')
    d = str(TODAY)
    value = {"id": "book-" + d, "type": "book", "date": d,
             "title": txt(raw.get("title"), "book.title"),
             "author": txt(raw.get("author"), "book.author", 2),
             "summary": txt(raw.get("summary"), "book.summary", 12),
             "source": url(raw.get("source"), "book.source"),
             "sections": sections(raw.get("sections"), "book", 6),
             "diagram_labels": raw.get("diagram_labels", [])}
    if any(len(s["body"]) < 170 for s in value["sections"]):
        raise ValueError("책 해설이 짧아 발행 중단")
    book_pdf(value, value["id"])
    value["pdf_url"] = BASE + "pdf/" + value["id"] + ".pdf"
    value["pdf_revision"] = 2
    value["original_url"] = value["source"]
    value["original_label"] = "책 원문·소개"
    return [value]

def news():
    raw = ask(
        f"한국 날짜 {TODAY}. {INTERESTS}. 지난 24~72시간 현대미술 뉴스와 이론 한국어 브리핑. "
        "뉴스 3~5건을 검색해 원 기사·날짜·출처를 확인. 확인 안 된 내용은 제외하고 건수를 억지로 "
        "채우지 말 것. 각 기사별로 사실, 쟁점, 작업 연결을 충분히 설명. 이론 개념 한 건은 "
        "쉬운 정의, 연구자, 작품 사례, 적용과 한계를 담을 것. 사실과 해석 구분. "
        'JSON {"news":[{"title":"","summary":"한 줄","source":"원 기사 HTTPS URL",'
        '"published_date":"YYYY-MM-DD","sections":[{"title":"","body":"한국어 설명"}]}],'
        '"theory":{"title":"","summary":"한 줄","source":"학술 HTTPS URL",'
        '"sections":[{"title":"","body":"한국어 설명"}]}}. 이론 섹션 4개 이상.')
    d = str(TODAY)
    out = []
    for i, n in enumerate(raw.get("news", [])[:5], 1):
        published = datetime.fromisoformat(txt(n.get("published_date"), "published_date", 10)).date()
        if abs((TODAY - published).days) > 4:
            raise ValueError("기사 날짜가 최근 범위 밖")
        out.append({"id": f"news-{d}-{i:02d}", "type": "news", "date": d,
                    "title": txt(n.get("title"), "news.title"),
                    "summary": txt(n.get("summary"), "news.summary", 12),
                    "source": url(n.get("source"), "news.source"),
                    "published_date": str(published),
                    "sections": sections(n.get("sections"), "news", 3)})
    t = raw.get("theory", {})
    out.append({"id": "theory-" + d, "type": "news", "date": d,
                "title": txt(t.get("title"), "theory.title"),
                "summary": txt(t.get("summary"), "theory.summary", 12),
                "source": url(t.get("source"), "theory.source"),
                "sections": sections(t.get("sections"), "theory", 4)})
    return out

def exhibitions():
    raw = ask(
        f"한국 날짜 {TODAY}. 서울 방문 가능 전시 우선, 해외 주요 전시 포함. "
        f"{INTERESTS}에 관심 있는 작가에게 현재 진행 중이거나 곧 개막하는 5~8개 전시를 "
        "공식 기관 페이지로 전시명·작가·장소·정확한 기간 검증. 관심 학과 졸업전, 좋은 갤러리도 "
        "공식 발표가 확인된 것만 포함. 한 줄 추천 이유와 핵심 작품·큐레토리얼 논점. "
        'JSON {"exhibitions":[{"title":"","author":"","venue":"","location":"서울 또는 도시",'
        '"start_date":"YYYY-MM-DD","end_date":"YYYY-MM-DD","source":"기관 공식 HTTPS URL",'
        '"category":"school 또는 art","why":"추천 이유 한 줄","summary":"한 줄",'
        '"sections":[{"title":"","body":"핵심 설명"}]}]}.')
    d = str(TODAY)
    items = []
    for i, e in enumerate(raw.get("exhibitions", []), 1):
        start = datetime.fromisoformat(txt(e.get("start_date"), "start", 10)).date()
        end = datetime.fromisoformat(txt(e.get("end_date"), "end", 10)).date()
        if end < TODAY or end < start or e.get("category") not in ("school", "art"):
            raise ValueError("종료일 또는 전시 구분 오류")
        x = {"id": f"exhibition-{d}-{i:02d}", "type": "exhibition", "date": d,
             "title": txt(e.get("title"), "exhibition.title"),
             "author": txt(e.get("author"), "exhibition.author", 2),
             "venue": txt(e.get("venue"), "exhibition.venue", 2),
             "location": txt(e.get("location"), "exhibition.location", 2),
             "start_date": str(start), "end_date": str(end),
             "period": f"{start} ~ {end}",
             "source": url(e.get("source"), "exhibition.source"),
             "category": e["category"], "why": txt(e.get("why"), "why", 12),
             "summary": txt(e.get("summary"), "summary", 12),
             "sections": sections(e.get("sections"), "exhibition", 1)}
        items.append(x)
    if len(items) < 5:
        raise ValueError("검증된 전시가 5개 미만")
    weekly = {"id": "weekly-" + d, "type": "exhibition", "date": d,
              "title": "주간 주요 전시", "summary": "이번 주 눈여겨볼 전시",
              "source": items[0]["source"],
              "sections": [{"title": x["title"],
                            "body": f"{x['author']} · {x['venue']} ({x['location']})\n{x['period']}\n{x['why']}\n{x['sections'][0]['body']}\n공식 출처: {x['source']}"}
                           for x in items]}
    return [weekly] + items

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=("daily", "weekly", "all", "check"), default="daily")
    mode = p.parse_args().mode
    data = json.loads(FEED.read_text(encoding="utf-8"))
    if not isinstance(data.get("items"), list):
        raise ValueError("피드 형식 오류")
    if mode == "check":
        print("Feed JSON OK")
        return
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY Secret이 등록되지 않았습니다")
    ids = {x["id"] for x in data["items"]}
    work = []
    if mode in ("daily", "all"):
        if "book-" + str(TODAY) not in ids: work.append(book)
        if "theory-" + str(TODAY) not in ids: work.append(news)
    if mode in ("weekly", "all") and "weekly-" + str(TODAY) not in ids:
        work.append(exhibitions)
    known_urls = {x.get("source") for x in data["items"] if x.get("type") == "news"}
    added = []
    for task in work:
        for entry in task():
            if entry["id"] in ids: continue
            if entry["type"] == "news" and entry.get("source") in known_urls: continue
            data["items"].append(entry)
            ids.add(entry["id"])
            added.append(entry["id"])
    FEED.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Added {len(added)} items: {added}")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Publishing stopped: {exc}", file=sys.stderr)
        raise
