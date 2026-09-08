import asyncio
import json

from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select

from app.core.database import AsyncSessionLocal
from app.core.jwt import create_access_token
from app.main import app
from app.models.coding import CodingQuestion
from app.models.user import User


async def get_existing_user_for_auth() -> User:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).limit(1))
        user = result.scalar_one_or_none()
        if user is None:
            raise RuntimeError('No existing user found in the database for API auth verification.')
        return user


async def verify_hidden_filter() -> None:
    with open('data/hidden_coding_question_ids.json', 'r', encoding='utf-8') as fh:
        hidden_payload = json.load(fh)

    hidden_ids = {item['question_id'] for item in hidden_payload.get('questions', [])}

    async with AsyncSessionLocal() as session:
        db_total = int((await session.scalar(select(func.count()).select_from(CodingQuestion))) or 0)
        visible_count = int((await session.scalar(
            select(func.count()).select_from(CodingQuestion).where(CodingQuestion.id.not_in(hidden_ids))
        )) or 0)
        print('database_total_rows', db_total)
        print('hidden_ids_count', len(hidden_ids))
        print('visible_count_from_db', visible_count)

    user = await get_existing_user_for_auth()
    token = create_access_token(str(user.id))

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://testserver') as client:
        resp = await client.get('/api/v1/coding/problems', headers={'Authorization': f'Bearer {token}'})
        results = resp.json()
        returned_ids = {item['id'] for item in results}
        api_visible_count = len(results)
        hidden_present = any(problem_id in hidden_ids for problem_id in returned_ids)
        print('api_status', resp.status_code)
        print('api_visible_count', api_visible_count)
        print('hidden_ids_present_in_api', hidden_present)
        print('expected_visible_count', 514)
        print('database_rows_still_595', db_total == 595)
        print('api_excludes_hidden_ids', not hidden_present and api_visible_count == 514)

        if resp.status_code != 200:
            raise RuntimeError(resp.text)
        if db_total != 595:
            raise RuntimeError(f'Database count mismatch: {db_total}')
        if hidden_present:
            raise RuntimeError('Hidden IDs were exposed to the API')
        if api_visible_count != 514:
            raise RuntimeError(f'Unexpected visible count: {api_visible_count}')

    print('DATABASE CHANGES: 0')


asyncio.run(verify_hidden_filter())
