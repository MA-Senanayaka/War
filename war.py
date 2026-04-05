import sys
import random
import os
import glob
import datetime

# Define the Classes of Cards 

class PlayingCard:
    def __init__(self, rank, suit, value):
        self.rank = rank    
        self.suit = suit    
        self.value = value  

    def __str__(self):
        return f"{self.rank}{self.suit}" if self.suit else f"{self.rank}"

# Creating Deck 

def initialize_deck():
    deck_list = []
    ranks_list = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    rank_scores = {str(i): i for i in range(2, 11)}
    rank_scores.update({'J': 11, 'Q': 12, 'K': 13, 'A': 14})
    suit_types = ['♥', '♦', '♣', '♠']
    for rank in ranks_list:
        for suit in suit_types:
            deck_list.append(PlayingCard(rank, suit, rank_scores[rank]))
    deck_list.append(PlayingCard("Joker", "Red", 15))
    deck_list.append(PlayingCard("Joker", "Black", 15))
    return deck_list

def shuffle_cards(deck_list):
    random.shuffle(deck_list)

# Logic of the war

def engage_war(player_deck, computer_deck, war_pile):
    if len(player_deck) < 4 or len(computer_deck) < 4:
        draw_count = min(len(player_deck), len(computer_deck))
    else:
        draw_count = 4

    player_war_cards = [player_deck.pop(0) for _ in range(draw_count)]
    computer_war_cards = [computer_deck.pop(0) for _ in range(draw_count)]

    war_pile.extend(player_war_cards)
    war_pile.extend(computer_war_cards)

    if player_war_cards[-1].value > computer_war_cards[-1].value:
        return "player"
    elif player_war_cards[-1].value < computer_war_cards[-1].value:
        return "computer"
    else:
        return engage_war(player_deck, computer_deck, war_pile)

# Simulate a Single Game Round 

def run_game():
    deck_list = initialize_deck()
    shuffle_cards(deck_list)
    midpoint = len(deck_list) // 2
    player_deck = deck_list[:midpoint]
    computer_deck = deck_list[midpoint:]
    
    game_data = []
    turn_count = 1
    player_collected = []
    computer_collected = []

    while player_deck and computer_deck:
        player_card = player_deck.pop(0)
        computer_card = computer_deck.pop(0)

        if player_card.value > computer_card.value:
            round_winner = "P"
            player_collected.extend([player_card, computer_card])
        elif player_card.value < computer_card.value:
            round_winner = "C"
            computer_collected.extend([player_card, computer_card])
        else:
            war_pile = [player_card, computer_card]
            war_winner = engage_war(player_deck, computer_deck, war_pile)
            if war_winner == "player":
                round_winner = "WAR (P)"
                player_collected.extend(war_pile)
            else:
                round_winner = "WAR (C)"
                computer_collected.extend(war_pile)

        game_data.append(f"{turn_count} : {player_card} vs {computer_card} -> {round_winner}")
        turn_count += 1

    if player_deck:
        player_collected.extend(player_deck)
    if computer_deck:
        computer_collected.extend(computer_deck)
    
    return game_data, player_collected, computer_collected

# Generating round logs

def create_round_log(round_num, game_data, player_collected, computer_collected):
    log_lines = []
    log_lines.append(f"Round {round_num} results")
    log_lines.append("No : P vs C -> Winner")
    for entry in game_data:
        log_lines.append(entry)
    log_lines.append("")
    log_lines.append(f"Player winnings count: {len(player_collected)}")
    log_lines.append(f"Computer winnings count: {len(computer_collected)}")
    if len(player_collected) > len(computer_collected):
        log_lines.append("Player won the game!")
    elif len(computer_collected) > len(player_collected):
        log_lines.append("Computer won the game!")
    else:
        log_lines.append("The game is a tie!")
    return "\n".join(log_lines)

# Save & View 

def store_game_log(log_data):
    timestamp = datetime.datetime.now()
    filename = timestamp.strftime("%y%m%d%H%M%S") + str(random.randint(1000, 9999)) + ".txt"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(log_data)
    return filename

def convert_log_to_html(txt_file):
    base_name = os.path.splitext(txt_file)[0]
    html_file = base_name + ".html"
    with open(txt_file, "r", encoding="utf-8") as file:
        content = file.read()
    html_content = f"<html><body><pre>{content}</pre></body></html>"
    with open(html_file, "w", encoding="utf-8") as file:
        file.write(html_content)
    return html_file

def display_history():
    logs = glob.glob("*.txt")
    if not logs:
        print("No past game logs found.")
        return
    for log in logs:
        print(f"--- {log} ---")
        with open(log, "r", encoding="utf-8") as file:
            print(file.read())
        print("\n")

# Main Function

def main():
    arguments = sys.argv[1:]
    if arguments and arguments[0].lower() == "history":
        display_history()
        return

    try:
        num_rounds = int(arguments[0]) if arguments else 1
        if num_rounds < 1 or num_rounds > 5:
            raise ValueError
    except (ValueError, IndexError):
        print("Invalid input! You can play up to five rounds only and must use integer numbers. Try again.")
        return

    all_logs = []
    for i in range(1, num_rounds + 1):
        game_data, player_collected, computer_collected = run_game()
        round_log = create_round_log(i, game_data, player_collected, computer_collected)
        all_logs.append(round_log)

    full_log = "\n\n".join(all_logs)
    print(full_log)
    txt_file = store_game_log(full_log)
    convert_log_to_html(txt_file)

if __name__ == "__main__":
    main()
