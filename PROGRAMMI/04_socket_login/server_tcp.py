import socket
from libreria import AlphaBot
import sqlite3

DB = "login.db"

IP_PORT = ("0.0.0.0", 10000)
BUFFER_SIZE = 4096

def command_alphabot(a, c):
    if c == "W":
        if a.left_obstacle() or a.right_obstacle(): # se rileva ostacoli davanti si ferma
            a.stop()
            print(f"Ostacolo rilevato davanti")
        else:
            a.forward()
    elif c == "S": 
        if a.left_obstacle(): # se rileva ostacoli a sinistra si ferma
            a.stop()
            print(f"Ostacolo rilevato a sinistra")
        else:
            a.backward()
    elif c == "D": # se rileva ostacoli a destra si ferma
        if a.right_obstacle():
            a.stop()
            print(f"Ostacolo rilevato a destra")
        else:
            a.right()
    elif c == "A":
        a.left()
    elif c == "ACCELERA":
        a.increase_speed()
        print(f"Velocità: {a.speed}")
    elif c == "RALLENTA":
        if a.speed > 30:  # 30 è indicativo, provalo sul robot
            a.decrease_speed()
        print(f"Velocità: {a.speed}")
    elif c == "STOP":
        a.stop()

def gestisci_database(username, password):
    database = sqlite3.connect(DB)
    cur = database.cursor()
    cur.execute("SELECT * FROM CREDENZIALI WHERE username=? AND password=?", (username, password))
    riga = cur.fetchone()
    database.close()
    return riga is not None


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(IP_PORT)
    s.listen()
    print("Server in attesa di connessione...")
    connection, address = s.accept()
    print(f"Client connesso: {address}")

    alphabot = AlphaBot()
    buffer = ""
    running = True
    autenticato = False

    try:
        while running:
            datas = connection.recv(BUFFER_SIZE)
            if not datas:  # il client ha chiuso la connessione
                break
            buffer += datas.decode()

            # estrae tutti i comandi completi (terminati da \n)
            while "\n" in buffer:
                command, buffer = buffer.split("\n", 1)

                if not autenticato:
                    username, password = command.split(";", 1)
                    if gestisci_database(username, password):
                        autenticato = True
                        connection.send("Accesso riuscito.".encode())
                        print(f"Accesso riuscito con {username}") 
                    else:
                        connection.send("Accesso negato, riprovare.".encode())
                        print(f"Accesso negato con {username}")
                    continue

                command = command.strip().upper()
                print(f"Ricevuto {command}")
                if command == "EXIT":
                    running = False
                    break
                command_alphabot(alphabot, command)
    finally:
        alphabot.cleanup()  # ferma sempre i motori, anche in caso di errore
        connection.close()
        s.close()

if __name__ == "__main__":
    main()