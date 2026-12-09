import sys, subprocess

def start_app() -> None:
    subprocess.run(["python", "manage.py", "migrate"])
    subprocess.run(["gunicorn", "buddy_reads.wsgi", "--bind", "0.0.0.0:8000"])

def make_migrations() -> None:
    subprocess.run(["python", "manage.py", "makemigrations"])

def main(args: list[str]) -> None:
    if "makemigrations" in args:
        make_migrations()
    else:
        start_app()

if __name__ == "__main__":
    main(sys.argv[1:])