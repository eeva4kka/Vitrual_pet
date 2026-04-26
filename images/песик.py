import json
import random
from tkinter.font import names

import pygame as pg

# Инициализация pg
pg.init()

# Размеры окна
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 550

ICON_SIZE = 80
PADDING = 5

BUTTON_WIDTH = 200
BUTTON_HEIGHT = 60

DOG_WIDTH = 290
DOG_HEIGHT = 480

MENU_NAV_XPAD = 90
MENU_NAV_YPAD = 130

FOOD_SIZE = 200

TOY_SIZE = 100

FPS = 60


font = pg.font.Font(None, 40)
mini_font = pg.font.Font(None, 15)
maxi_font = pg.font.Font(None, 200)

def load_image(file, width, height):
    image = pg.image.load(file).convert_alpha()
    image = pg.transform.scale(image, (width, height))
    return image


def text_render(text):
    return font.render(str(text), True, "black")

class Item:
    def __init__(self, name, price, file, is_using, is_bought):
        self.name = name
        self.price = price
        self.file = file
        self.is_bought = is_bought
        self.is_using = is_using

        self.image = load_image(file, DOG_WIDTH // 1.7, DOG_HEIGHT // 1.7)
        self.full_image = load_image(file, DOG_WIDTH, DOG_HEIGHT)

class ClothesMenu:
    def __init__(self, game, data):
        self.game = game
        self.menu_page = load_image("menu/menu_page.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        self.button_label_off = load_image("menu/bottom_label_off.png", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.button_label_on = load_image("menu/bottom_label_on.png", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.top_label_off = load_image("menu/top_label_off.png", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.top_label_on = load_image("menu/top_label_on.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        self.items = []
        for item in data:
            self.items.append(Item(item["name"], item["price"], item["image"], item["is_using"], item["is_bought"]))

        self.current_item = 0

        self.item_rect = self.items[0].image.get_rect()
        self.item_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 15)

        self.next_button = Button("Вперед", SCREEN_WIDTH - MENU_NAV_XPAD - BUTTON_WIDTH,SCREEN_HEIGHT - MENU_NAV_YPAD,
                                  width=int(BUTTON_WIDTH // 1.2), height=int(BUTTON_HEIGHT // 1.2),
                                  func=self.to_next)

        self.back_button = Button("Назад", MENU_NAV_XPAD + 30, SCREEN_HEIGHT - MENU_NAV_YPAD,
                                  width=int(BUTTON_WIDTH // 1.2), height=int(BUTTON_HEIGHT // 1.2),
                                  func=self.to_back)

        self.buy_button = Button("Купить", SCREEN_WIDTH // 2 - int(BUTTON_WIDTH // 1.5) // 2, SCREEN_HEIGHT // 2 + 95,
                                 width=int(BUTTON_WIDTH // 1.5), height=int(BUTTON_HEIGHT // 1.5),
                                 func=self.buy)

        self.use_button = Button("Надеть", MENU_NAV_XPAD + 30, SCREEN_HEIGHT - MENU_NAV_YPAD - 62,
                                 width=int(BUTTON_WIDTH // 1.2), height=int(BUTTON_HEIGHT // 1.2),
                                 func=self.use)

        self.update_text_surfaces()

    def update_text_surfaces(self):
        item = self.items[self.current_item]

        self.price_text = text_render(item.price)
        self.price_text_rect = self.price_text.get_rect(center=(SCREEN_WIDTH // 2, 180))

        self.name_text = text_render(item.name)
        self.name_text_rect = self.name_text.get_rect(center=(SCREEN_WIDTH // 2, 120))

        self.use_text = text_render("Надето")
        self.use_text_rect = self.use_text.get_rect(midright=(SCREEN_WIDTH - 150, 130))

        self.buy_text = text_render("Куплено")
        self.buy_text_rect = self.buy_text.get_rect(midright=(SCREEN_WIDTH - 140, 200))

    def update(self):
        self.next_button.update()
        self.back_button.update()
        self.buy_button.update()
        self.use_button.update()

    def is_clicked(self, event):
        self.next_button.is_clicked(event)
        self.back_button.is_clicked(event)
        self.buy_button.is_clicked(event)
        self.use_button.is_clicked(event)

    def to_next(self):
        if self.current_item != len(self.items) - 1:
            self.current_item += 1
            self.update_text_surfaces()

    def to_back(self):
        if self.current_item != 0:
            self.current_item -= 1
            self.update_text_surfaces()

    def buy(self):
        item = self.items[self.current_item]
        if self.game.money >= item.price and item.is_bought == False:
            self.game.money -= item.price
            item.is_bought = True

    def use(self):
        item = self.items[self.current_item]
        if item.is_bought == True:
            item.is_using = not item.is_using

    def draw(self, screen):
        item = self.items[self.current_item]

        screen.blit(self.menu_page, (0, 0))

        screen.blit(item.image, self.item_rect)

        if item.is_bought:
            screen.blit(self.button_label_on, (0, 0))
        else:
            screen.blit(self.button_label_off, (0, 0))
        screen.blit(self.buy_text, self.buy_text_rect)

        if item.is_using:
            screen.blit(self.top_label_on, (0, 0))
        else:
            screen.blit(self.top_label_off, (0, 0))
        screen.blit(self.use_text, self.use_text_rect)

        screen.blit(self.name_text, self.name_text_rect)
        screen.blit(self.price_text, self.price_text_rect)

        self.next_button.draw(screen)
        self.back_button.draw(screen)
        self.buy_button.draw(screen)
        self.use_button.draw(screen)

class Food:
    def __init__(self, name, price, file, satiety, medicine_power=0):
        self.name = name
        self.price = price
        self.satiety = satiety
        self.medicine_power = medicine_power
        self.image = load_image(file, FOOD_SIZE, FOOD_SIZE)

class FoodMenu:
    def __init__(self, game):
        self.game = game
        self.menu_page = load_image("menu/menu_page.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        self.button_label_off = load_image("menu/bottom_label_off.png", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.button_label_on = load_image("menu/bottom_label_on.png", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.top_label_off = load_image("menu/top_label_off.png", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.top_label_on = load_image("menu/top_label_on.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        self.items = [Food("Мясо", 30, "food/meat.png", 10),
                      Food("Корм", 40, "food/dog food.png", 15),
                      Food("Элитный корм", 100, "food/dog food elite.png", 25, medicine_power=2),
                      Food("Лекарство", 200, "food/medicine.png", 0, medicine_power=10),
                      Food("Яблоко", 15, "food/apple.png", 5),
                      Food("Косточка", 20, "food/bone.png", 3)
                      ]

        self.current_item = 0

        self.item_rect = self.items[0].image.get_rect()
        self.item_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 15)

        self.next_button = Button("Вперед", SCREEN_WIDTH - MENU_NAV_XPAD - BUTTON_WIDTH,
                                  SCREEN_HEIGHT - MENU_NAV_YPAD,
                                  width=int(BUTTON_WIDTH // 1.2), height=int(BUTTON_HEIGHT // 1.2),
                                  func=self.to_next)

        self.back_button = Button("Назад", MENU_NAV_XPAD + 30, SCREEN_HEIGHT - MENU_NAV_YPAD,
                                  width=int(BUTTON_WIDTH // 1.2), height=int(BUTTON_HEIGHT // 1.2),
                                  func=self.to_back)

        self.buy_button = Button("Съесть", SCREEN_WIDTH // 2 - int(BUTTON_WIDTH // 1.5) // 2,
                                 SCREEN_HEIGHT // 2 + 95,
                                 width=int(BUTTON_WIDTH // 1.5), height=int(BUTTON_HEIGHT // 1.5),
                                 func=self.buy)

        self.update_text_surfaces()

    def update_text_surfaces(self):
        item = self.items[self.current_item]

        self.price_text = text_render(item.price)
        self.price_text_rect = self.price_text.get_rect(center=(SCREEN_WIDTH // 2, 180))

        self.name_text = text_render(item.name)
        self.name_text_rect = self.name_text.get_rect(center=(SCREEN_WIDTH // 2, 120))

    def update(self):
        self.next_button.update()
        self.back_button.update()
        self.buy_button.update()

    def is_clicked(self, event):
        self.next_button.is_clicked(event)
        self.back_button.is_clicked(event)
        self.buy_button.is_clicked(event)

    def to_next(self):
        if self.current_item != len(self.items) - 1:
            self.current_item += 1
            self.update_text_surfaces()

    def to_back(self):
        if self.current_item != 0:
            self.current_item -= 1
            self.update_text_surfaces()

    def buy(self):
        item = self.items[self.current_item]
        if self.game.money >= item.price:
            self.game.money -= item.price

            self.game.satiety += item.satiety
            if self.game.satiety > 100:
                self.game.satiety = 100

            self.game.health += item.medicine_power
            if self.game.health > 100:
                self.game.health = 100

    def draw(self, screen):
        item = self.items[self.current_item]

        screen.blit(self.menu_page, (0, 0))

        screen.blit(item.image, self.item_rect)

        screen.blit(self.name_text, self.name_text_rect)
        screen.blit(self.price_text, self.price_text_rect)

        self.next_button.draw(screen)
        self.back_button.draw(screen)
        self.buy_button.draw(screen)

class Toy(pg.sprite.Sprite):
    def __init__(self):
        pg.sprite.Sprite.__init__(self)

        toy_files = ["toys/ball.png", "toys/blue bone.png", "toys/red bone.png"]
        file = random.choice(toy_files)

        self.image = load_image(file, TOY_SIZE, TOY_SIZE)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(MENU_NAV_XPAD, SCREEN_WIDTH - MENU_NAV_XPAD - TOY_SIZE)
        self.rect.y = MENU_NAV_YPAD - TOY_SIZE
        self.speed = 1

    def update(self):
        self.rect.y += self.speed

        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Dog(pg.sprite.Sprite):
    def __init__(self):
        pg.sprite.Sprite.__init__(self)

        self.image = load_image("dog.png", DOG_WIDTH // 2, DOG_HEIGHT // 2)
        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 135)

    def update(self):
        keys = pg.key.get_pressed()

        if (keys[pg.K_a] or keys[pg.K_LEFT]) and self.rect.left > MENU_NAV_XPAD:
            self.rect.left -= 1

        elif (keys[pg.K_d] or keys[pg.K_RIGHT]) and self.rect.right < SCREEN_WIDTH - MENU_NAV_XPAD:
            self.rect.left += 1



class MiniGame:
    def __init__(self, game):
        self.game = game

        self.background = load_image("game_background.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        self.dog = Dog()
        self.toys = pg.sprite.Group()
        self.score = 0

        self.start_time = pg.time.get_ticks()
        self.interval = 1000 * 10

        self.toy_timer = pg.time.get_ticks()
        self.toy_interval = 1000

    def new_game(self):
        self.dog = Dog()
        self.toys = pg.sprite.Group()
        self.score = 0

        self.start_time = pg.time.get_ticks()
        self.interval = 1000 * 10

        self.toy_timer = pg.time.get_ticks()
        self.toy_interval = 15000

    def update(self):
        self.dog.update()
        self.toys.update()

        if random.randint(0, 100) == 0:
            self.toys.add(Toy())

        hits = pg.sprite.spritecollide(self.dog, self.toys, True, pg.sprite.collide_rect_ratio(0.6))

        self.score += len(hits)

        if pg.time.get_ticks() - self.start_time > self.interval:
            self.game.happiness += int(self.score // 2)
            self.game.mode = "Main"

    def draw(self, screen):
        screen.blit(self.background, (0, 0))

        screen.blit(self.dog.image, self.dog.rect)

        screen.blit(text_render(f"Счет: {self.score}"), (MENU_NAV_XPAD + 20, 80))

        self.toys.draw(screen)

class Button:
    def __init__(self, text, x, y, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, text_font=font, func = None) :
        self.idle_image = load_image ("button.png", width, height)
        self.pressed_image = load_image("button_clicked.png", width, height)
        self.image = self.idle_image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.func = func

        self.text_font = text_font
        self.text = self.text_font.render(str(text), True, "black")
        self.text_rect = self.text.get_rect()
        self.text_rect.center = self.rect.center

        self.is_pressed = False

    def draw(self, screen):
        screen.blit(self.image, self.rect)
        screen.blit(self.text, self.text_rect)

    def update(self):
        mouse_pos = pg.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos):
            if self.is_pressed:
                self.image = self.pressed_image
            else:
                self.image = self.idle_image

    def is_clicked(self, event):
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.is_pressed = True
                self.func()
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                self.is_pressed = False

class Game:
    def __init__(self):

        # Создание окна
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pg.display.set_caption("Виртуальный питомец")

        with open("save.json", encoding="utf-8") as f:
            data = json.load(f)

        self.happiness = data["happiness"]
        self.satiety = data["satiety"]
        self.health = data["health"]

        self.money = data["money"]

        self.coins_per_second = data["coins_per_second"]
        self.costs_of_upgrade = {}
        for key, value in data["costs_of_upgrade"].items():
            self.costs_of_upgrade[int(key)] = value

        self.items_on = []

        self.mode = "Main"

        # Создание фона
        self.background = load_image("background.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        # Создание иконок
        self.happiness_image = load_image("happiness.png", ICON_SIZE, ICON_SIZE)
        self.satiety_image = load_image("satiety.png", ICON_SIZE, ICON_SIZE)
        self.health_image = load_image("health.png", ICON_SIZE, ICON_SIZE)
        self.money_image = load_image("money.png", ICON_SIZE, ICON_SIZE)

        button_x = SCREEN_WIDTH - BUTTON_WIDTH - PADDING

        self.eat_button = Button("Еда",button_x, PADDING + ICON_SIZE,
                                 func=self.food_menu_on)

        self.clothes_button = Button("Одежда",button_x, PADDING + ICON_SIZE * 2,
                                     func=self.clothes_menu_on)

        self.games_button = Button("Игры",button_x, PADDING + ICON_SIZE * 2 + ICON_SIZE,
                                   func=self.game_on)

        self.INCREASE_COINS = pg.USEREVENT + 1
        pg.time.set_timer(self.INCREASE_COINS, 1000)

        self.DECREASE = pg.USEREVENT + 2
        pg.time.set_timer(self.DECREASE, 1000)

        self.upgrade_button = Button("Улучшить", SCREEN_WIDTH - ICON_SIZE, 0,
                                     width=BUTTON_WIDTH // 3, height=BUTTON_HEIGHT // 3,
                                     text_font=mini_font, func=self.increase_money)

        self.buttons = [self.eat_button, self.clothes_button, self.games_button, self.upgrade_button]

        self.clothes_menu = ClothesMenu(self, data["clothes"])

        self.food_menu = FoodMenu(self)

        self.mini_game = MiniGame(self)

        # Создание собаки
        self.dog_image = load_image("dog.png", DOG_WIDTH, DOG_HEIGHT)

        # Создание лиц
        self.happy_face = load_image("happy_face.png", DOG_WIDTH, DOG_HEIGHT)
        self.sad_face = load_image("sad_face.png", DOG_WIDTH, DOG_HEIGHT)
        self.sick_face = load_image("sick_face.png", DOG_WIDTH, DOG_HEIGHT)

        self.clock = pg.time.Clock()

        self.run()


    def clothes_menu_on(self):
        self.mode = "Clothes menu"

    def food_menu_on(self):
        self.mode = "Food menu"

    def game_on(self):
        self.mode = "Mini game"
        self.mini_game.new_game()

    def increase_money(self):
        for cost in self.costs_of_upgrade:
            if self.costs_of_upgrade[cost] == False and self.money >= cost:
                self.money -= cost
                self.coins_per_second += 1
                self.costs_of_upgrade[cost] = True

    def run(self):
        while True:
            self.event()
            self.update()
            self.draw()
            self.clock.tick(FPS)

    def event(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.mode == "Game over":
                    data = {
                        "happiness": 100,
                        "satiety": 100,
                        "health": 100,
                        "money": 0,
                        "coins_per_second": 1,
                        "costs_of_upgrade": {
                            "100": False,
                            "1000": False,
                            "5000": False,
                            "10000": False
                        },
                        "clothes": [
                            {
                                "name": "Синяя футболка",
                                "price": 10,
                                "image": "items/blue t-shirt.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Ботинки",
                                "price": 45,
                                "image": "items/boots.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Шляпа",
                                "price": 50,
                                "image": "items/hat.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Бантик",
                                "price": 55,
                                "image": "items/bow.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Кепка",
                                "price": 70,
                                "image": "items/cap.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Золотая цепь",
                                "price": 100,
                                "image": "items/gold chain.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Красная футболка",
                                "price": 15,
                                "image": "items/red t-shirt.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Серебряная цепь",
                                "price": 90,
                                "image": "items/silver chain.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Очки",
                                "price": 55,
                                "image": "items/sunglasses.png",
                                "is_using": False,
                                "is_bought": False
                            },
                            {
                                "name": "Желтая футболка",
                                "price": 20,
                                "image": "items/yellow t-shirt.png",
                                "is_using": False,
                                "is_bought": False
                            }
                        ]
                    }

                else:
                    data = {
                        "happiness": self.happiness,
                        "satiety": self.satiety,
                        "health": self.health,
                        "money": self.money,
                        "coins_per_second": self.coins_per_second,
                        "costs_of_upgrade": {
                            "100": self.costs_of_upgrade[100],
                            "1000": self.costs_of_upgrade[1000],
                            "5000": self.costs_of_upgrade[5000],
                            "10000": self.costs_of_upgrade[10000],
                        },
                        "clothes": []
                    }

                    for item in self.clothes_menu.items:
                        data["clothes"].append({"name": item.name,
                                                "price": item.price,
                                                "image": item.file,
                                                "is_using": item.is_using,
                                                "is_bought": item.is_bought, })

                with open("save.json", "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False)


                pg.quit()
                exit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.mode = "Main"

            if event.type == self.INCREASE_COINS:
                self.money += self.coins_per_second

            if event.type == self.DECREASE:
                chance = random.randint(1, 10)
                if chance <= 5:
                    self.satiety -= 1
                elif 5 < chance <= 9:
                    self.happiness -= 1
                else:
                    self.health -= 1

            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                self.money += self.coins_per_second

            if self.mode == "Main":
                for button in self.buttons:
                    button.is_clicked(event)

            elif self.mode == "Clothes menu":
                self.clothes_menu.is_clicked(event)

            elif self.mode == "Food menu":
                self.food_menu.is_clicked(event)


    def update(self):
        if self.mode == "Clothes menu":
            self.clothes_menu.update()

        elif self.mode == "Food menu":
            self.food_menu.update()

        elif self.mode == "Mini game":
            self.mini_game.update()

        else:
            for button in self.buttons:
                button.update()

        if self.happiness <= 0 or self.satiety <= 0 or self.health <= 0:
            self.mode = "Game over"

    def draw(self):
        # Отрисовка фона
        self.screen.blit(self.background, (0, 0))

        # Отрисовка иконок
        self.screen.blit(self.happiness_image, (PADDING, PADDING))
        self.screen.blit(text_render(self.happiness), (PADDING + ICON_SIZE, PADDING * 7))

        self.screen.blit(self.satiety_image, (PADDING, PADDING + ICON_SIZE))
        self.screen.blit(text_render(self.satiety), (PADDING + ICON_SIZE, PADDING * 23))

        self.screen.blit(self.health_image, (PADDING, PADDING + ICON_SIZE * 2))
        self.screen.blit(text_render(self.health), (PADDING + ICON_SIZE, PADDING * 39))

        self.screen.blit(self.money_image, (SCREEN_WIDTH - ICON_SIZE - PADDING - 2, PADDING))
        self.screen.blit(text_render(self.money), (SCREEN_WIDTH - 140, PADDING * 7))

        for button in self.buttons:
            button.draw(self.screen)

        dog_pos = SCREEN_WIDTH // 2 - DOG_WIDTH // 2, SCREEN_HEIGHT - DOG_HEIGHT

        # Отрисовка собаки
        self.screen.blit(self.dog_image, dog_pos)

        if self.happiness < 30 or self.satiety < 30:
            face = self.sad_face

        elif self.health < 30:
            face = self.sick_face

        else:
            face = self.happy_face

        self.screen.blit(face, dog_pos)

        for item in self.clothes_menu.items:
            if item.is_using:
                self.screen.blit(item.full_image, dog_pos)

        if self.mode == "Clothes menu":
            self.clothes_menu.draw(self.screen)

        if self.mode == "Food menu":
            self.food_menu.draw(self.screen)

        if self.mode == "Mini game":
            self.mini_game.draw(self.screen)

        if self.mode == "Game over":
            text = maxi_font.render("ПРОИГРЫШ", True, "red")
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT / 2))
            self.screen.blit(text, text_rect)

        pg.display.flip()


if __name__ == "__main__":
    Game()
