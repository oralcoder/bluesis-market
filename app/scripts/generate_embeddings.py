import asyncio
import asyncpg
from sentence_transformers import SentenceTransformer
import os

# 모델 로드 (CPU 작업이므로 동기적으로 실행해도 괜찮습니다)
print("Loading model...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
print("Model loaded! Embedding dimension:", model.get_sentence_embedding_dimension())

async def main():
    conn = await asyncpg.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "bluesis_market"),
        user=os.getenv("DB_USER", "bluesis_user"),
        password=os.getenv("DB_PASSWORD", "bluesis_password")
    )
    
    try:
        print("\n=== Generating product embeddings ===")
        
        # 데이터 조회 (fetch 사용)
        rows = await conn.fetch("""
            SELECT product_id, product_name, COALESCE(description, '') as description
            FROM products
            WHERE is_active = TRUE
            ORDER BY product_id
        """)
        
        print(f"Target products: {len(rows)}")

        for i, row in enumerate(rows):
            product_id = row['product_id']
            name = row['product_name']
            desc = row['description']

            # 임베딩 생성 (CPU 작업)
            text = f"{name}. {desc}" if desc else name
            embedding = model.encode(text)

            # 벡터를 문자열 포맷으로 변환 '[0.123, 0.456, ...]'
            embedding_str = str(embedding.tolist())

            # DB 업데이트
            await conn.execute(
                "UPDATE products SET embedding = $1 WHERE product_id = $2",
                embedding_str, product_id
            )

            if (i + 1) % 100 == 0:
                print(f"Processed {i + 1} products...")

        print(f"✅ Generated embeddings for {len(rows)} products")

    except Exception as e:
        print(f"Error occurred: {e}")
        
    finally:
        # 6. 연결 종료
        await conn.close()
        print("DB Connection closed.")

if __name__ == "__main__":
    asyncio.run(main())