import random
import turtle

screen = turtle.Screen()
screen.setup(1000, 700)
screen.title('Blackjack 21')
screen.bgcolor('darkgreen')
screen.tracer(0)
pen = turtle.Turtle()
pen.hideturtle()
pen.speed(0)
pen.penup()


def make_deck():
    cards = []
    for suit in ['♠', '♥', '♦', '♣']:
        for rank in ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']:
            cards.append((rank, suit))
    cards = cards * 7
    random.shuffle(cards)
    return cards


def score(hand):
    total = 0
    aces = 0
    for rank, suit in hand:
        if rank == 'A':
            total += 11
            aces += 1
        elif rank in ['J', 'Q', 'K']:
            total += 10
        else:
            total += int(rank)
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total


def label(x, y, text, size=16, color='white'):
    pen.goto(x, y)
    pen.color(color)
    pen.write(text, align='center', font=('Arial', size, 'bold'))


def rectangle(x, y, width, height, color):
    pen.goto(x, y)
    pen.setheading(0)
    pen.color('black', color)
    pen.pendown()
    pen.begin_fill()
    for i in range(2):
        pen.forward(width)
        pen.left(90)
        pen.forward(height)
        pen.left(90)
    pen.end_fill()
    pen.penup()


def draw_card(card, x, y):
    if card == '?':
        rectangle(x, y, 60, 80, 'navy')
        label(x + 30, y + 24, '?', 24)
    else:
        rank, suit = card
        rectangle(x, y, 60, 80, 'white')
        color = 'black'
        if suit in ['♥', '♦']:
            color = 'red'
        label(x + 30, y + 24, rank + suit, 20, color)


def draw_hand(hand, center, y):
    spacing = min(65, 370 // max(1, len(hand)))
    x = center - ((len(hand) - 1) * spacing + 60) / 2
    for card in hand:
        draw_card(card, x, y)
        x += spacing


def can_double():
    return playing and len(hands[active]) == 2 and balance >= bets[active]


def can_split():
    hand = hands[active]
    return len(hands) == 1 and len(hand) == 2 and hand[0][0] == hand[1][0] and balance >= bets[active]


def button(x, name, enabled):
    color = 'gold' if enabled else 'gray'
    rectangle(x, -315, 140, 45, color)
    label(x + 70, -304, name, 15, 'black')


def display():
    pen.clear()
    label(0, 305, 'BLACKJACK 21', 26)
    label(0, 265, 'Dealer' if playing or not dealer else 'Dealer: ' + str(score(dealer)))
    if playing:
        draw_hand([dealer[0], '?'], 0, 175)
    else:
        draw_hand(dealer, 0, 175)
    for i in range(len(hands)):
        center = 0 if len(hands) == 1 else -235 + i * 470
        title = 'Hand ' + str(i + 1) + ': ' + str(score(hands[i]))
        if playing and i == active:
            title += '  (Your turn)'
        label(center, 105, title)
        draw_hand(hands[i], center, 15)
        label(center, -20, 'Bet: ' + str(bets[i]))
    label(0, -75, 'Available chips: ' + str(balance))
    label(0, -125, message, 16)
    if not playing:
        label(0, -165, 'Choose next bet: ' + str(selected_bet), 16)
        for i in range(len(bet_options)):
            amount = bet_options[i]
            x = -300 + i * 120
            color = 'gray'
            if amount <= balance:
                color = 'gold' if amount == selected_bet else 'white'
            rectangle(x, -225, 110, 40, color)
            label(x + 55, -215, str(amount), 15, 'black')
    button(-375, 'HIT', playing)
    button(-225, 'STAND', playing)
    button(-75, 'DOUBLE', can_double())
    button(75, 'SPLIT', playing and can_split())
    button(225, 'DEAL' if not hands else 'NEXT ROUND', not playing and selected_bet <= balance and selected_bet > 0)
    screen.update()


def start_round():
    global deck, hands, dealer, bets, active, balance, playing, message
    if selected_bet <= 0 or balance < selected_bet:
        message = 'Not enough chips for another round.'
        display()
        return
    if len(deck) < 52:
        deck = make_deck()
    balance -= selected_bet
    bets = [selected_bet]
    hands = [[deck.pop(), deck.pop()]]
    dealer = [deck.pop(), deck.pop()]
    active = 0
    playing = True
    message = 'Choose Hit, Stand, Double or Split.'
    if score(hands[0]) == 21 or score(dealer) == 21:
        playing = False
        if score(hands[0]) == 21 and score(dealer) == 21:
            balance += selected_bet
            message = 'Both have Blackjack! Tie.'
        elif score(hands[0]) == 21:
            balance += selected_bet * 2.5
            message = 'Blackjack! Player wins 3:2.'
        else:
            message = 'Dealer Blackjack!'
    display()


def finish_round():
    global balance, playing, message
    playing = False
    dealer_plays = False
    for hand in hands:
        if score(hand) <= 21:
            dealer_plays = True
    if dealer_plays:
        while score(dealer) < 17:
            dealer.append(deck.pop())
    results = []
    for i in range(len(hands)):
        total = score(hands[i])
        if total > 21:
            result = 'Bust'
        elif score(dealer) > 21 or total > score(dealer):
            balance += bets[i] * 2
            result = 'Win'
        elif total == score(dealer):
            balance += bets[i]
            result = 'Tie'
        else:
            result = 'Lose'
        results.append('Hand ' + str(i + 1) + ': ' + result)
    message = ' | '.join(results)
    display()


def next_hand():
    global active
    active += 1
    while active < len(hands) and score(hands[active]) >= 21:
        active += 1
    if active == len(hands):
        active -= 1
        finish_round()
    else:
        display()


def click(x, y):
    global balance, message, selected_bet
    if not playing and -225 <= y <= -185:
        for i in range(len(bet_options)):
            left = -300 + i * 120
            if left <= x <= left + 110 and bet_options[i] <= balance:
                selected_bet = bet_options[i]
                display()
        return
    if not -315 <= y <= -270:
        return
    if not playing:
        if 225 <= x <= 365 and 0 < selected_bet <= balance:
            start_round()
        return
    if -375 <= x <= -235:
        hands[active].append(deck.pop())
        if score(hands[active]) >= 21:
            next_hand()
    elif -225 <= x <= -85:
        next_hand()
    elif -75 <= x <= 65 and can_double():
        balance -= bets[active]
        bets[active] *= 2
        hands[active].append(deck.pop())
        next_hand()
    elif 75 <= x <= 215 and can_split():
        balance -= bets[active]
        card = hands[0].pop()
        hands[0].append(deck.pop())
        hands.append([card, deck.pop()])
        bets.append(bets[0])
        if score(hands[0]) == 21:
            next_hand()
    display()


balance = 1000
deck = make_deck()
bet_options = [1, 10, 25, 50, 100]
selected_bet = 50
hands = []
dealer = []
bets = []
active = 0
playing = False
message = 'Choose your bet, then click DEAL.'
display()
screen.onclick(click)
screen.mainloop()
