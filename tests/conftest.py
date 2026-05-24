import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from dotenv import load_dotenv
load_dotenv()
# conftest.py는 load_dotenv 전용. BASE_URL은 각 테스트 파일에서 직접 선언.
