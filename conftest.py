from db.db_session_creator import get_db_session_proxy
import pytest



@pytest.fixture(scope="function")
def session():
    yield get_db_session_proxy(create_engine=True, echo=True, connect_args={"check_same_thread": False})

