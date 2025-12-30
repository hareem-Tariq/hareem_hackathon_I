import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Verify required environment variables are set
required_vars = ['GROQ_API_KEY', 'QDRANT_URL', 'QDRANT_API_KEY']
missing_vars = [var for var in required_vars if not os.getenv(var)]
if missing_vars:
    raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

from qdrant_client import QdrantClient

client = QdrantClient(
    url=os.environ['QDRANT_URL'], 
    api_key=os.environ['QDRANT_API_KEY']
)

collections = client.get_collections()
print('Collections:', [c.name for c in collections.collections])

if 'book' in [c.name for c in collections.collections]:
    info = client.get_collection('book')
    print('Collection book exists')
    print('Points count:', info.points_count if hasattr(info, 'points_count') else 'Unknown')
else:
    print('Collection book does not exist')