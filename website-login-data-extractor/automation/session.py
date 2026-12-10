from automation.config import SESSION_PATH


def save_session(context):

    SESSION_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    context.storage_state(
        path=str(SESSION_PATH)
    )

    print("[SUCCESS] Browser session saved")


def session_exists():

    return SESSION_PATH.exists()


def clear_session():

    if SESSION_PATH.exists():

        SESSION_PATH.unlink()

        print("[INFO] Saved session cleared")