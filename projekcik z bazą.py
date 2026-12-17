
import sqlite3


class BazaDanych:

    def polacz(self):
        self.polaczenie = sqlite3.connect("biblioteka2.db")
        self.kursor = self.polaczenie.cursor()
    try:
        def utworz_tabele(self):
            self.kursor.execute("""
                CREATE TABLE IF NOT EXISTS ksiazki (
                    id_ksiazki INTEGER PRIMARY KEY AUTOINCREMENT,
                    tytul TEXT NOT NULL,
                    autor TEXT NOT NULL,
                    rok INTEGER
                )
            """)
            self.kursor.execute("""
                CREATE TABLE IF NOT EXISTS uzytkownicy (
                    id_uzytkownika INTEGER PRIMARY KEY AUTOINCREMENT,
                    login TEXT NOT NULL,
                    haslo TEXT NOT NULL,
                    typ_uzytkownika TEXT NOT NULL
                )
            """)
            self.kursor.execute("""
                CREATE TABLE IF NOT EXISTS wypozyczenia (
                    id_wypozyczenia INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_uzytkownika INTEGER,
                    id_ksiazki INTEGER,
                    status INTEGER DEFAULT 1
                )
            """)
            self.polaczenie.commit()
    except sqlite3.Error:
                print("Blad: Nie dodaje bazy")

    def zamknij(self):
        self.polaczenie.close()

        uzytkownicy = [
            ('mikolaj_golonka','haslo123','Admin'),
            ('adam_malysz','makowiec67','Admin'),
            ('marcin_pudzianowski','oranzada20','Klient'),
            ('maryla_lodowicz','jakiesnapewno','Klient'),
            ('zenek_martyniuk','admin234','Klient'),
            ('marcin_najman','maslo456','Klient')
        ]
        self.kursor.executemany(
            'INSERT OR IGNORE INTO uzytkownicy (imie, nazwisko, typ_uzytkownika) VALUES (?, ?, ?)', uzytkownicy)


class Biblioteka:

    def dodaj_ksiazke(self, baza):
        try:
            tytul = input("Podaj tytul: ")
            autor = input("Podaj autora: ")
            rok = int(input("Podaj rok wydania: "))

            if not tytul.strip() or not autor.strip():
                print("Tytul i autor nie moga byc puste!")
                return

            baza.kursor.execute(
                "INSERT INTO ksiazki (tytul, autor, rok) VALUES (?, ?, ?)",
                (tytul, autor, rok)
            )

            baza.polaczenie.commit()
            print("Dodano ksiazke!")

        except ValueError:
            print("Rok musi byc liczba!")

        except sqlite3.Error as blad:
            print("Blad bazy danych:", blad)

    def wyswietl_ksiazki(self, baza):
        try:
            baza.kursor.execute("SELECT * FROM ksiazki")
            ksiazki = baza.kursor.fetchall()

            if not ksiazki:
                print("Brak ksiazek w bibliotece.")
                return

            for ksiazka in ksiazki:
                status = "Dostepna" if ksiazka[4] else "Wypozyczona"

                print(
                    f"ID: {ksiazka[0]} | "
                    f"Tytul: {ksiazka[1]} | "
                    f"Autor: {ksiazka[2]} | "
                    f"Rok: {ksiazka[3]} | "
                    f"Status: {status}"
                )

        except sqlite3.Error as blad:
            print("Blad:", blad)


    def wyszukaj_ksiazke(self, baza):
        tytul = input("Podaj tytul do wyszukania: ")

        baza.kursor.execute(
            "SELECT * FROM ksiazki WHERE tytul LIKE ?",
            ('%' + tytul + '%',)
        )

        wyniki = baza.kursor.fetchall()

        if wyniki:
            for ksiazka in wyniki:
                print(ksiazka)
        else:
            print("Nie znaleziono ksiazki.")

    def usun_ksiazke(self, baza):
        try:
            id_ksiazki = int(input("Podaj ID ksiazki: "))

            baza.kursor.execute(
                "DELETE FROM ksiazki WHERE id = ?",
                (id_ksiazki,)
            )

            baza.polaczenie.commit()

            if baza.kursor.rowcount > 0:
                print("Usunieto ksiazke.")
            else:
                print("Nie znaleziono ksiazki.")

        except ValueError:
            print("ID musi byc liczba!")

    def edytuj_ksiazke(self, baza):
        try:
            id_ksiazki = int(input("Podaj ID ksiazki: "))
            nowy_tytul = input("Podaj nowy tytul: ")
            nowy_autor = input("Podaj nowego autora: ")

            baza.kursor.execute("""
                UPDATE ksiazki
                SET tytul = ?, autor = ?
                WHERE id = ?
            """, (nowy_tytul, nowy_autor, id_ksiazki))

            baza.polaczenie.commit()

            if baza.kursor.rowcount > 0:
                print("Zmieniono dane ksiazki.")
            else:
                print("Nie znaleziono ksiazki.")

        except ValueError:
            print("ID musi byc liczba!")

    def wypozycz_ksiazke(self, baza):
        try:
            id_ksiazki = int(input("Podaj ID ksiazki: "))

            baza.kursor.execute("""
                UPDATE wypozyczenia
                SET dostepna = 0
                WHERE id = ? AND dostepna = 1
            """, (id_ksiazki,))

            baza.polaczenie.commit()

            if baza.kursor.rowcount > 0:
                print("Wypozyczono ksiazke.")
            else:
                print("Ksiazka jest juz wypozyczona lub nie istnieje.")

        except ValueError:
            print("ID musi byc liczba!")

    def zwroc_ksiazke(self, baza):
        try:
            id_ksiazki = int(input("Podaj ID ksiazki: "))

            baza.kursor.execute("""
                UPDATE wypozyczenia
                SET dostepna = 1
                WHERE id = ? AND dostepna = 0
            """, (id_ksiazki,))

            baza.polaczenie.commit()

            if baza.kursor.rowcount > 0:
                print("Zwrócono ksiazke.")
            else:
                print("Ksiazka nie jest wypozyczona lub nie istnieje.")

        except ValueError:
            print("ID musi byc liczba!")

    def liczba_ksiazek(self, baza):
        baza.kursor.execute("SELECT COUNT(*) FROM ksiazki")
        wynik = baza.kursor.fetchone()

        print("Liczba ksiazek:", wynik[0])


def menu_admina():

    baza = BazaDanych()
    biblioteka = Biblioteka()

    baza.polacz()
    baza.utworz_tabele()

    while True:
        print("\n========== BIBLIOTEKA ==========")
        print("1. Dodaj ksiazke")
        print("2. Wyswietl ksiazki")
        print("3. Wyszukaj ksiazke")
        print("4. Usun ksiazke")
        print("5. Edytuj ksiazke")
        print("6. Wypozycz ksiazke")
        print("7. Zwroc ksiazke")
        print("8. Policz ksiazki")
        print("0. Wyjscie")
        print("================================")

        wybor = input("Wybierz opcje: ")

        if wybor == "1":
            biblioteka.dodaj_ksiazke(baza)

        elif wybor == "2":
            biblioteka.wyswietl_ksiazki(baza)

        elif wybor == "3":
            biblioteka.wyszukaj_ksiazke(baza)

        elif wybor == "4":
            biblioteka.usun_ksiazke(baza)

        elif wybor == "5":
            biblioteka.edytuj_ksiazke(baza)

        elif wybor == "6":
            biblioteka.wypozycz_ksiazke(baza)

        elif wybor == "7":
            biblioteka.zwroc_ksiazke(baza)

        elif wybor == "8":
            biblioteka.liczba_ksiazek(baza)

        elif wybor == "0":
            print("Zamykanie programu...")
            baza.zamknij()
            break

        else:
            print("Nieprawidlowa opcja!")

menu_admina()
