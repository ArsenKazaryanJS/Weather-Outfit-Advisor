# Точка входа — запуск приложения
# Флаг --cli запускает без GUI (для Docker)

import sys


def main():
    if "--cli" in sys.argv:
        from app.agent.chain import run_agent
        from app.config import DEFAULT_CITY

        city = DEFAULT_CITY
        for i, arg in enumerate(sys.argv):
            if arg == "--city" and i + 1 < len(sys.argv):
                city = sys.argv[i + 1]

        print(f"Getting outfit advice for {city}...\n")
        print(run_agent(city))
    else:
        from app.ui.main_window import MainWindow
        app = MainWindow()
        app.mainloop()


if __name__ == "__main__":
    main()
