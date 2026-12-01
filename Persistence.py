from dataclasses import dataclass
import json
from json import JSONDecodeError

class Json_TournamentData:
    players: list[Json_PlayerData]

    # Name of winner, null if no winner exists.
    tournament_winner: str

    # Player names
    non_matched_players: list[str]

    recorded_matches: list[Json_RecordedMatchData]

    # Names of matched players.
    match_ups: dict[str, str]

    def __init__(self):
        self.players = []
        self.tournament_winner = None
        self.non_matched_players = []
        self.recorded_matches = []
        self.match_ups = dict[str, str]()

    def serialize_from_tournament_object(self, tournament):
        self.players = self.players_to_json(tournament.players)
        
        if tournament.tournament_winner != None:
            self.tournament_winner = tournament.tournament_winner.name
        
        self.non_matched_players = []
        
        for non_matched_player in tournament.non_matched_players:
            self.non_matched_players.append(non_matched_player.name)
        
        self.recorded_matches = self.recorded_match_to_json(tournament.recorded_matches)
        
        self.match_ups = dict[str, str]()
        
        for matched_player_one, matched_player_two in tournament.match_ups.items():
            self.match_ups[matched_player_one.name] = matched_player_two.name

        return self

    def players_to_json(self, players) -> list[Json_PlayerData]:
        new_list = []

        for player in players:
            json = Json_PlayerData(player)

            new_list.append(json)

        return new_list

    def recorded_match_to_json(self, matches) -> list[Json_RecordedMatchData]:
        new_list = []
    
        for match in matches:
            if match.winner == None:
                continue

            json = Json_RecordedMatchData(match)
    
            new_list.append(json)
    
        return new_list

class Json_PlayerData:
    name: str

    points: int

    out_of_tournament: bool

    def __init__(self, player):
        self.name = player.name
        self.points = player.points
        self.out_of_tournament = player.out_of_tournament

# For recorded matches, not currently active matches.
class Json_RecordedMatchData:
    # Names of players

    player_one: str
    player_two: str

    winner: str

    def __init__(self, match):
        self.player_one = match.player_one.name
        self.player_two = match.player_two.name

        self.winner = match.winner.name

# This Json setup is a pretty big mess, but I don't have time to redo this :)
# So I just did research on this and found a solution for what I was doing, hope this is okay!
# And no, I didn't just copy and paste, I actually took the time to understand what this was doing.
from types import SimpleNamespace

class Json_ReaderWriter:
    file_path: str

    def __init__(self, file_path):
        self.file_path = file_path

    def reset(self):
        with open(self.file_path, "w") as file:
            file.write("")

    def write(self, data: Json_TournamentData):
        with open(self.file_path, "w") as file:
            json.dump(data, file, default=vars, indent=4)

    def read(self) -> Json_TournamentData:
        try:
            with open(self.file_path, "r") as file:
                raw = json.load(file)

                if raw == "" or raw == None:
                    return None
        except FileNotFoundError as e:
            # Just continue with a fresh slate.
            return None
        # Corrupted file OR empty file
        except JSONDecodeError as e:
            return None

        if raw is None:
            return None

        data = Json_TournamentData()

        data.players = [SimpleNamespace(**p) for p in raw["players"]]

        data.tournament_winner = raw["tournament_winner"]
        
        data.non_matched_players = raw["non_matched_players"]

        data.recorded_matches = [SimpleNamespace(**m) for m in raw["recorded_matches"]]

        data.match_ups = raw["match_ups"]

        return data