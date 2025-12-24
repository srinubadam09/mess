from app import app, db, User
with app.app_context():
    db.drop_all()
    db.create_all()

    # Dummy users
    u1 = User(username="student1", password="123", role="Student")
    u2 = User(username="mr1", password="123", role="MR")
    u3 = User(username="supervisor1", password="123", role="Supervisor")
    u4 = User(username="committee1", password="123", role="Committee")
    db.session.add_all([u1, u2, u3, u4])
    db.session.commit()

    print("Database ready with dummy users")
