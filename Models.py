from Persistence import Json_TournamentData
from Persistence import Json_ReaderWriter

class Tournament:
    tournament_winner: Player

    # All players.
    players: list[Player]

    # Players who are not matched with another player.
    non_matched_players: list[Player]

    # Previously recorded matches
    recorded_matches: list[Match]

    # A Dictionary of two Players that indicate who is matched up with who.
    match_ups: dict[Player, Player]

    reader_writer: Json_ReaderWriter

    def Serialize(self) -> Json_TournamentData:
        json = Json_TournamentData()

        return json.serialize_from_tournament_object(self)

    def Save(self):
        data = self.Serialize()

        self.reader_writer.write(data)

    def Deserialize(self, json_data: Json_TournamentData):
        for json_player in json_data.players:
            player = Player(json_player.name)

            player.points = json_player.points
            player.out_of_tournament = json_player.out_of_tournament

            self.players.append(player)

        if json_data.tournament_winner != None:
            self.tournament_winner = self.get_player_from_name(json_data.tournament_winner)

        for non_matched_player in json_data.non_matched_players:
            player = self.get_player_from_name(non_matched_player)

            if player == None:
                continue

            self.non_matched_players.append(player)

        for recorded_match in json_data.recorded_matches:
            player_one = self.get_player_from_name(recorded_match.player_one)
            player_two = self.get_player_from_name(recorded_match.player_two)
            winner = self.get_player_from_name(recorded_match.winner)

            if player_one == None or player_two == None or winner == None:
                continue

            match = Match(player_one, player_two)

            match.winner = winner

            self.recorded_matches.append(match)

        for json_player_one, json_player_two in json_data.match_ups.items():
            player_one = self.get_player_from_name(json_player_one)
            player_two = self.get_player_from_name(json_player_two)

            if player_one == None or player_two == None:
                continue

            self.match_ups[player_one] = player_two

        self.try_match_players()

    def get_player_from_name(self, player_name) -> Player:
        for player in self.players:
            if player.name == player_name:
                return player

        return None

    def __init__(self, resetting = False):
        self.tournament_winner = None
        self.players = []
        self.non_matched_players = []
        self.recorded_matches = []
        self.match_ups = {}

        self.reader_writer = Json_ReaderWriter("tournament_data.json")

        if not resetting:
            data = self.reader_writer.read()

            if data != None:
                self.Deserialize(data)
        else:
            self.reader_writer.reset()

        pass

    def __str__(self):
        output = "===== TOURNAMENT PLAYERS =====\n\n"

        if len(self.players) == 0:
            output += "There are no players."
        else:
            for player in self.players:
                player_str = f"{player} ({player.points} points)"

                if player.out_of_tournament:
                    player_str += " (out of tournament)"

                output += f"{player_str}\n"

        return output

    def print_standings(self):
        if len(self.match_ups) == 0:
            return

        print()
        print("===== STANDINGS =====")
        print()

        for player_one, player_two in self.match_ups.items():
            print(f"{player_one.name} VS {player_two.name}")

    def print_match_history(self):
        if len(self.recorded_matches) == 0:
            print("There is no match history.")
            return
        
        print()
        print("===== MATCH HISTORY =====")
        print()

        for match in self.recorded_matches:
            print(match)

    def add_player(self, new_player: Player):
        if self.tournament_winner != None:
            raise Exception(f"Tournament is over! {self.tournament_winner} won!\nReset the tournament to play again.")

        if self.players.__contains__(new_player):
            raise Exception("Player object already exists.")

        self.players.append(new_player)
        self.non_matched_players.append(new_player)

        self.try_match_players()

        self.Save()

    # returns a list of players who are still in the tournament.
    def __get_in_tournament_players(self) -> list[Player]:
        p = []

        for player in self.players:
            if not player.out_of_tournament:
                p.append(player)

        return p

    def check_tournament_winner(self):
        players_in_tournament = self.__get_in_tournament_players()

        if len(self.players) > 1 and len(players_in_tournament) == 1:
            winner = self.tournament_winner = players_in_tournament[0]

            print()
            print("===========")

            print(f"{winner} has won the tournament with {winner.points} points!")

            print("===========")
            print()

            #declare winner
            pass

    # returns the other player this player is matched with.
    def __get_other_player_in_matchup(self, from_player: Player) -> Player:
        for player in self.match_ups.keys():
            if player == from_player:
                return self.match_ups[player]
            
            elif self.match_ups[player] == from_player:
                return player

        return None

    def remove_player(self, player_name: str):
        found_player: Player

        for player in self.players:
            if player.name != player_name:
                continue

            found_player = player
            break

        if found_player is None:
            raise Exception("Player not found.")

        self.players.remove(player)

        if found_player in self.non_matched_players:
            self.non_matched_players.remove(found_player)

        opponent = self.__get_other_player_in_matchup(found_player)

        if opponent is not None:
            self.match_ups.pop(found_player, None)
            self.match_ups.pop(opponent, None)

            self.non_matched_players.append(opponent)
            self.try_match_players()

            if self.tournament_winner == found_player:
                self.tournament_winner = None

            if not found_player.out_of_tournament:
                self.check_tournament_winner()

        self.Save()

    def requeue_player(self, winner: Player, loser: Player):
        if self.match_ups.get(winner) == loser:
            del self.match_ups[winner]
        elif self.match_ups.get(loser) == winner:
            del self.match_ups[loser]

        self.non_matched_players.append(winner)
        self.try_match_players()
        self.check_tournament_winner()

    # Tries to match all non_matched_players with another player if possible.
    def try_match_players(self):
        # No two players to match together.
        if len(self.non_matched_players) < 2:
            return

        player_two = self.non_matched_players.pop(1)
        player_one = self.non_matched_players.pop(0)

        self.match_ups[player_one] = player_two

class Player:
    name: str

    # Whether or not the player lost a round and got booted from the tournament.
    out_of_tournament: bool

    # Basically just how many wins the player got.
    points: int

    def __init__(self, name):
        if len(name) < 3:
            raise Exception("Name must have at least three characters.")
        elif len(name) > 25:
            raise Exception("Name cannot have more than 25 characters.")

        self.name = name
        self.out_of_tournament = False
        self.points = 0
        
        pass

    def __str__(self):
        return self.name

    pass

class Match:
    # The key is the valid input, and the value is what that input beats.
    valid_inputs = {
        "paper": "rock",
        "scissors": "paper",
        "rock": "scissors"
    }

    player_one: Player
    player_two: Player

    winner: Player
    loser: Player

    def __str__(self):
        winner = ""

        if winner != None and winner != "None":
            winner = f"(Winner: {self.winner}) "

        return f"====== {self.player_one} VS {self.player_two} {winner}======"

    def __init__(self, player_one: Player, player_two: Player):
        if player_one == None or player_two == None:
            raise Exception("Cannot create a match with no player(s).")

        self.player_one = player_one
        self.player_two = player_two

        self.winner = None
        self.loser = None
        pass

    def is_valid_input(self, input) -> bool:
        return self.valid_inputs.__contains__(input)

    def __ask_for_valid_input(self, player: Player) -> str:
        player_input = input(f"Enter {player}'s choice! (rock, paper, or scissors): ")

        while not self.is_valid_input(player_input):
            player_input = input(f"Invalid choice, please enter either 'rock,' 'paper,' or 'scissors': ")

        return player_input

    def __handle_winner_and_loser(self, winner: Player, loser: Player):
            if winner == None or loser == None:
                raise ValueError("Winner or loser parameter was not provided.")
            
            self.winner = winner
            self.loser = loser

            winner.points += 1

            loser.out_of_tournament = True

            print(f"{winner.name} wins!\nThey now have {winner.points} points.\n")
            print(f"{loser.name} has been kicked from the tournament with {loser.points} points.")

    def __decide_winner(self, player_one_choice: str, player_two_choice: str):
        if player_one_choice == player_two_choice:
            print(f"Both players chose {player_one_choice}!\nRedo the round:")
            
            # Redo the round
            self.__play_round()
            return

        # Player one won
        if self.valid_inputs[player_one_choice] == player_two_choice:

            self.__handle_winner_and_loser(self.player_one, self.player_two)

            return

        # Player two won
        if self.valid_inputs[player_two_choice] == player_one_choice:

            self.__handle_winner_and_loser(self.player_two, self.player_one)

            return

        raise ValueError("Invalid choices provided.")

    # Requests the actual inputs, this is different from the function below.
    # This also gets called if the decide_winner function sees that both players chose the same thing.
    def __play_round(self):
        if self.winner is not None:
            return

        player_one_choice = self.__ask_for_valid_input(self.player_one)
        player_two_choice = self.__ask_for_valid_input(self.player_two)

        self.__decide_winner(player_one_choice, player_two_choice)
    
    def start_match(self):
        # If this match was already played, don't let it start again just in-case.
        if self.winner is not None:
            return

        # Uses the str function!
        print(self)
        print()

        self.__play_round()
