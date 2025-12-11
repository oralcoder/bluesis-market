import sys
import os
import asyncio
import asyncpg
from sentence_transformers import SentenceTransformer

# 모델 로드 (동기 작업)
print("Loading model...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
print("Model loaded!")

async def main():
    # 검색어 처리
    query = sys.argv[1] if len(sys.argv) > 1 else "신선한 양파"
    print(f"🔍 검색어: {query}\n")

    # 임베딩 생성
    embedding = model.encode(query)
    # 리스트를 문자열 포맷 '[0.1, 0.2, ...]'로 변환
    embedding_str = str(embedding.tolist())

    # DB 연결 (asyncpg)
    conn = await asyncpg.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "bluesis_market"),
        user=os.getenv("DB_USER", "bluesis_user"),
        password=os.getenv("DB_PASSWORD", "bluesis_password")
    )

    try:
        # 벡터 검색 쿼리 실행
        sql = """
            SELECT 
                product_id,
                product_name,
                COALESCE(description, '') as description,
                unit_price,
                origin,
                ROUND((1 - (embedding <=> $1::vector))::numeric, 4) AS similarity
            FROM products
            WHERE embedding IS NOT NULL 
              AND is_active = TRUE
            ORDER BY embedding <=> $1::vector
            LIMIT 10
        """

        # fetch: 결과를 리스트로 반환
        results = await conn.fetch(sql, embedding_str)

        #결과 출력
        print(f"\n🔍 검색어: {query} (상위 10개)")
        print("=" * 60)

        for row in results:
            product_id = row['product_id']
            name = row['product_name']
            description = row['description'] or '-'
            price = row['unit_price']
            origin = row['origin'] or '-'
            similarity = row['similarity']

            # 한 건씩 블록 형태로 출력
            print(f"[{product_id}] {name}")
            print(f"💰 가격: {price:,}원  |  🏳️ 원산지: {origin}  |  📊 유사도: {similarity}")
            print(f"📝 설명: {description}")
            print("-" * 60) # 구분선

        if not results:
            print("검색 결과가 없습니다.")

    finally:
        # 7. 연결 종료
        await conn.close()

if __name__ == "__main__":
    asyncio.run(main())