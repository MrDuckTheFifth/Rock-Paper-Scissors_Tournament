from Models import Match
from Models import Player
from Models import Tournament

active_tournament = Tournament()

def show_menu():
    print()
    print("=== ROCK-PAPER-SCISSORS TOURNAMENT ===")
    print("1. View rules")
    print("2. Add a player")
    print("3. Remove player")
    print("4. Play next match")
    print("5. View standings")
    print("6. View match history")
    print("7. Reset tournament")
    print("8. Exit")
    print()

def view_rules():
    print("===== RULES =====")
    print()

    print("You and one other player will be put against each other in a game of rock, paper, scissors.")
    print("Based on which choice you choose, you may get different outcomes:")

    print()
    print("rock beats scissors")
    print("scissors beats paper")
    print("paper beats rock")
    print()

    print("If both players choose the exact same choice, they'll be prompted to choose another choice.")
    print("However, if one person beats the other, they'll move on in the tournament and the losing player will be eliminated.")

def add_player():
    try:
        name = input("Enter the player's name: ")

        for player in active_tournament.players:
            if player.name == name:
                raise Exception("Another player already has that name.")

        new_player = Player(name)

        active_tournament.add_player(new_player)
    except Exception as e:
        print(e)
        pass
    else:
        print(f"{new_player} has been added to the tournament!")

def remove_player():
    print(active_tournament)
    print()
    player_name = input("Enter a player's name to remove them: ")

    try:
        active_tournament.remove_player(player_name)

        print(f"Successfully removed {player_name}!")
    except Exception as e:
        print(e)

def play_next_match():
    if active_tournament.tournament_winner != None:
        print(f"Tournament is over! {active_tournament.tournament_winner} won!\nReset the tournament to play again.")
        return

    if len(active_tournament.match_ups) == 0:
        print("There are not enough players to start a match.")
        return

    player_one, player_two = next(iter(active_tournament.match_ups.items()))

    match = Match(player_one, player_two)

    match.start_match()

    active_tournament.recorded_matches.append(match)
    active_tournament.requeue_player(match.winner, match.loser)
    active_tournament.Save()

def view_standings():
    print(active_tournament)
    active_tournament.print_standings()

def view_match_history():
    active_tournament.print_match_history()

def reset():
    global active_tournament

    active_tournament = Tournament(resetting = True)

    print()
    print("Tournament has been reset.")

while True:
    show_menu()

    choice = input("Enter your choice (1-8): ")

    if choice == "1":
        view_rules()
    elif choice == "2":
        add_player()
    elif choice == "3":
        remove_player()
    elif choice == "4":
        play_next_match()
    elif choice == "5":
        view_standings()
    elif choice == "6":
        view_match_history()
    elif choice == "7":
        reset()
    elif choice == "8":
        print("Goodbye!")
        break
    else:
        print("Invalid selection. Please choose 1-8.")