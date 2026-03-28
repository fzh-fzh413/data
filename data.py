import requests
import os
import json
import time

# ====== 配置 ======
BASE_URL = "https://paper-api.example.com"
API_KEY = "replace-with-raw-key"

SAVE_DIR = "nlp_dataset"
PDF_DIR = os.path.join(SAVE_DIR, "pdfs")
os.makedirs(PDF_DIR, exist_ok=True)

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}

# NLP 查询关键词
QUERY = "natural language processing OR transformer OR BERT"

MAX_PAPERS = 50   # 你要的数据量
PER_PAGE = 20

# ====== Step 1: 搜索论文 ======
def search_papers():
    papers = []
    cursor = None

    while len(papers) < MAX_PAPERS:
        params = {
            "q": QUERY,
            "mode": "summary",
            "fields": "id,title,year,authors,externalids.DOI",
            "limit": PER_PAGE
        }

        if cursor:
            params["cursor"] = cursor

        resp = requests.get(
            f"{BASE_URL}/v1/papers/search",
            headers=HEADERS,
            params=params,
            timeout=10
        )
        resp.raise_for_status()

        data = resp.json()

        items = data["data"]["items"]
        papers.extend(items)

        print(f"已获取 {len(papers)} 篇论文")

        cursor = data.get("meta", {}).get("next_cursor")
        if not cursor:
            break

        time.sleep(1)  # 防止限流

    return papers[:MAX_PAPERS]


# ====== Step 2: 下载 PDF ======
def download_pdf(paper_id):
    url = f"{BASE_URL}/v1/papers/{paper_id}/pdf"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        if resp.status_code == 200:
            filepath = os.path.join(PDF_DIR, f"{paper_id}.pdf")
            with open(filepath, "wb") as f:
                f.write(resp.content)
            return filepath
        else:
            print(f"PDF不存在: {paper_id}")
            return None
    except Exception as e:
        print(f"下载失败 {paper_id}: {e}")
        return None


# ====== Step 3: 构建数据集 ======
def build_dataset():
    papers = search_papers()
    dataset = []

    for paper in papers:
        paper_id = paper["id"]
        title = paper.get("title", "")

        print(f"下载中: {title}")

        pdf_path = download_pdf(paper_id)

        if pdf_path:
            dataset.append({
                "id": paper_id,
                "title": title,
                "year": paper.get("year"),
                "pdf_path": pdf_path
            })

        time.sleep(0.5)

    # 保存 metadata
    with open(os.path.join(SAVE_DIR, "dataset.json"), "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    print(f"完成，共 {len(dataset)} 篇论文")


if __name__ == "__main__":
    build_dataset()