import uvicorn

from gaia.config import settings


def main() -> None:
    uvicorn.run("gaia.app:app", host="0.0.0.0", port=settings.port)


if __name__ == "__main__":
    main()
