import argparse

from interface.app import BeliApp


def main():
    parser = argparse.ArgumentParser(
        description="Beli — Sistema de Gestão Veterinária"
    )

    parser.add_argument(
        "--demo",
        action="store_true",
        help="Inicializa o sistema com dados fictícios."
    )

    argumentos = parser.parse_args()

    app = BeliApp(
        demonstracao=argumentos.demo
    )

    app.mainloop()


if __name__ == "__main__":
    main()