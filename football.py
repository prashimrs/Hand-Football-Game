import random
import time

# ─────────────────────────────────────────────
#  DISPLAY HELPERS
# ─────────────────────────────────────────────

def divider(char="─", width=50):
    print(char * width)

def header(text):
    divider("═")
    print(f"  {text}")
    divider("═")

def section(text):
    divider()
    print(f"  {text}")
    divider()

def scoreboard(player_score, ai_score, target):
    print(f"\n   YOU {player_score}  —  {ai_score}  AI   (first to {target})\n")

# ─────────────────────────────────────────────
#  TOSS
# ─────────────────────────────────────────────

def do_toss():
    section("COIN TOSS")
    choice = input("  Call it — Heads or Tails? (h/t): ").strip().lower()
    while choice not in ("h", "t"):
        choice = input("  Enter 'h' for Heads or 't' for Tails: ").strip().lower()

    result = random.choice(("h", "t"))
    result_name = "Heads" if result == "h" else "Tails"
    print(f"\n   Flipping... it's {result_name}!")
    time.sleep(1)

    if choice == result:
        print("   You won the toss! You start with the ball.")
        return "player"
    else:
        print("    AI won the toss! AI starts with the ball.")
        return "ai"

# ─────────────────────────────────────────────
#  INPUT HELPERS
# ─────────────────────────────────────────────

def get_player_number(prompt, valid_range):
    """
    Returns the integer the player typed, even if out of valid_range
    (caller decides what to do with invalid input).
    Returns None only on non-integer input (treated same as invalid).
    """
    raw = input(prompt).strip()
    try:
        return int(raw)
    except ValueError:
        return None

def ai_pick(valid_range):
    return random.randint(valid_range[0], valid_range[1])

# ─────────────────────────────────────────────
#  POSSESSION PHASE  (3 chances, numbers 1-6)
# ─────────────────────────────────────────────

def possession_phase(ball_holder, player_score, ai_score, target):
    """
    Returns the ball_holder after the possession phase ends.
    Ends when:
      - numbers match  → other side gets ball (fresh 3 chances)
      - invalid number → other side gets ball (fresh 3 chances)
      - 3 chances used without a match → move to shooting phase
    Returns "shoot" signal when 3 passes complete without change.
    """
    while True:
        section(f"  {'YOU HAVE' if ball_holder == 'player' else 'AI HAS'} THE BALL")
        scoreboard(player_score, ai_score, target)
        print("  Pass the ball — pick a number 1 to 6 (3 chances)")

        for attempt in range(1, 4):
            print(f"\n  --- Chance {attempt} of 3 ---")

            ai_num = ai_pick((1, 6))

            if ball_holder == "player":
                p_num = get_player_number("  Your number (1-6): ", (1, 6))

                # invalid input
                if p_num is None or not (1 <= p_num <= 6):
                    print(f"    Invalid number! AI gets the ball.")
                    time.sleep(1)
                    return "ai"

                print(f"    AI picked: {ai_num}")

                if p_num == ai_num:
                    print(f"    Numbers match ({p_num})! AI steals the ball!")
                    time.sleep(1)
                    return "ai"
                else:
                    print(f"    No match. You keep possession.")

            else:  # AI has ball
                p_num = get_player_number("  Your number (1-6) to intercept: ", (1, 6))

                # invalid input by player while AI has ball → AI keeps ball?
                # Rule: "opposition gets the ball" on invalid, so AI gives ball to player
                if p_num is None or not (1 <= p_num <= 6):
                    print(f"    Invalid number! You gift the ball to AI (AI gets fresh chances).")
                    time.sleep(1)
                    return "ai"

                print(f"    AI picked: {ai_num}")

                if p_num == ai_num:
                    print(f"    Numbers match ({p_num})! You intercept — ball is yours!")
                    time.sleep(1)
                    return "player"
                else:
                    print(f"    No match. AI keeps possession.")

        # 3 chances exhausted with no change → time to shoot
        print("\n    3 passes complete — SHOOTING TIME!")
        time.sleep(1)
        return "shoot"

# ─────────────────────────────────────────────
#  SHOOTING PHASE  (numbers 1-3)
# ─────────────────────────────────────────────

def shooting_phase(ball_holder, player_score, ai_score, target):
    """
    Returns (player_score, ai_score, next_ball_holder).
    After a goal or save, the team that conceded/defended gets the ball.
    """
    section(f"  {'YOU ARE' if ball_holder == 'player' else 'AI IS'} SHOOTING!")
    scoreboard(player_score, ai_score, target)
    print("  Shoot — pick a number 1 to 3")

    ai_num = ai_pick((1, 3))

    if ball_holder == "player":
        p_num = get_player_number("  Your shot (1-3): ", (1, 3))

        if p_num is None or not (1 <= p_num <= 3):
            print("    Invalid number! Shot doesn't count. AI gets the ball.")
            time.sleep(1)
            return player_score, ai_score, "ai"

        print(f"    AI (goalkeeper) picked: {ai_num}")

        if p_num == ai_num:
            print("    SAVED! AI blocked your shot!")
            time.sleep(1)
            return player_score, ai_score, "player"   # defender (AI) → no, conceding team gets ball
            # "team that conceded/defended gets the ball next"
            # defender saved → defender gets ball? The rule says "defended gets the ball"
            # So AI defended → AI gets the ball
        else:
            print("    GOAAAAL! You scored!")
            player_score += 1
            time.sleep(1)
            return player_score, ai_score, "ai"   # AI conceded → AI gets ball

    else:  # AI shooting
        p_num = get_player_number("  Your save attempt (1-3): ", (1, 3))

        if p_num is None or not (1 <= p_num <= 3):
            print("    Invalid number! AI scores automatically!")
            ai_score += 1
            time.sleep(1)
            return player_score, ai_score, "player"  # you conceded → you get ball

        print(f"    AI shot: {ai_num}")

        if p_num == ai_num:
            print("    GREAT SAVE! You blocked the AI's shot!")
            time.sleep(1)
            return player_score, ai_score, "player"   # you defended → you get ball
        else:
            print("    AI scored! Unlucky.")
            ai_score += 1
            time.sleep(1)
            return player_score, ai_score, "player"   # you conceded → you get ball

# ─────────────────────────────────────────────
#  MAIN GAME LOOP
# ─────────────────────────────────────────────

def play_game():
    header("   HAND FOOTBALL")
    print("  Pick numbers, pass the ball, score goals!")
    print("  First to the target score wins.\n")

    # Choose target score
    while True:
        try:
            target = int(input("  Set the target score (e.g. 3, 5, 10): ").strip())
            if target >= 1:
                break
            print("  Target must be at least 1.")
        except ValueError:
            print("  Please enter a valid number.")

    # Toss
    ball_holder = do_toss()
    player_score = 0
    ai_score = 0

    # Game loop
    while player_score < target and ai_score < target:
        # Possession phase
        result = possession_phase(ball_holder, player_score, ai_score, target)

        if result == "shoot":
            # Shooting phase
            player_score, ai_score, ball_holder = shooting_phase(
                ball_holder, player_score, ai_score, target
            )
        else:
            # Possession changed
            ball_holder = result

        scoreboard(player_score, ai_score, target)

    # Result
    header("  FULL TIME!")
    scoreboard(player_score, ai_score, target)
    if player_score >= target:
        print("   YOU WIN! Brilliant performance!\n")
    else:
        print("    AI WINS! Better luck next time.\n")

# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    while True:
        play_game()
        again = input("  Play again? (y/n): ").strip().lower()
        if again != "y":
            print("\n  Thanks for playing! \n")
            break


