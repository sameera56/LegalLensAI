from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database.database import Base
from app.schemas.auth import UserLogin, UserOut, UserRegister
from app.services.auth_service import authenticate_user, register_user, verify_password


def test_register_and_authenticate_user_with_sqlite(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'auth.db'}")
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        registration = UserRegister(
            email="legal.test@example.com",
            full_name="Legal Test",
            password="safe-test-password",
        )
        user = register_user(db, registration)

        assert verify_password(registration.password, user.password_hash)
        assert authenticate_user(
            db,
            UserLogin(email=registration.email, password=registration.password),
        ).id == user.id
        assert authenticate_user(
            db,
            UserLogin(email=registration.email, password="wrong-password"),
        ) is None

        response = UserOut.model_validate(user)
        assert response.id == user.id
        assert response.model_dump(mode="json")["id"] == str(user.id)
