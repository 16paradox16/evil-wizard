# evil_wizard.py
"""
Defeat the Evil Wizard — Turn-Based OOP Mini-Project

Features:
- Four player classes: Warrior, Mage, Archer, Paladin
- Two unique abilities per class
- Healing with max-health cap
- Randomized attack damage per hit
- Turn-based battle vs Evil Wizard (regenerates, occasional strong attack)
- Clean separation of concerns, docstrings, and input validation

Author: (Your Name)
"""

import random
from typing import List, Tuple


# =========================
# Core Model
# =========================
class Character:
    """Base character with name, health, attack range, and common actions."""

    def __init__(self, name: str, health: int, atk_min: int, atk_max: int):
        self.name = name
        self.health = health
        self.max_health = health
        self.atk_min = atk_min
        self.atk_max = atk_max

    # ---- State helpers ----
    def is_alive(self) -> bool:
        """Return True if the character still has HP."""
        return self.health > 0

    def roll_damage(self) -> int:
        """Random damage within the character's attack range."""
        return random.randint(self.atk_min, self.atk_max)

    # ---- Combat core ----
    def attack(self, opponent: "Character") -> None:
        """Perform a basic attack against an opponent."""
        dmg = self.roll_damage()
        print(f"{self.name} attacks {opponent.name} for {dmg} damage!")
        opponent.receive_attack(dmg)

    def receive_attack(self, dmg: int) -> None:
        """
        Default damage intake. Subclasses can override to add shields/evades.
        Ensures HP never drops below 0 and prints defeat message.
        """
        self.health = max(0, self.health - dmg)
        print(f"{self.name} now has {self.health}/{self.max_health} HP.")
        if self.health == 0:
            print(f"{self.name} has been defeated!")

    def heal(self, amount: int = 25) -> None:
        """Heal up to `amount` HP, capped at max_health; cannot heal when defeated."""
        if not self.is_alive():
            print(f"{self.name} cannot heal when defeated.")
            return
        before = self.health
        self.health = min(self.max_health, self.health + amount)
        gained = self.health - before
        print(f"{self.name} heals {gained} HP. ({self.health}/{self.max_health})")

    def display_stats(self) -> None:
        """Show health and base attack range."""
        print(f"{self.name} — HP: {self.health}/{self.max_health} | ATK: {self.atk_min}-{self.atk_max}")

    # ---- Ability API (override in subclasses) ----
    def ability_menu(self) -> List[str]:
        """Return a list of ability labels for this class."""
        return []

    def use_ability(self, choice: str, target: "Character") -> None:
        """Dispatch ability by choice; subclasses override to implement abilities."""
        print("No special abilities for this class.")


# =========================
# Player Classes
# =========================
class Warrior(Character):
    """
    Warrior: sturdy fighter.
    Abilities:
      1) Power Strike — heavy single hit (base roll + 10)
      2) Rally — heal 20 HP
    """
    def __init__(self, name: str):
        super().__init__(name, health=140, atk_min=18, atk_max=28)

    def ability_menu(self) -> List[str]:
        return ["Power Strike (big hit)", "Rally (heal 20 HP)"]

    def use_ability(self, choice: str, target: Character) -> None:
        if choice == "1":
            dmg = self.roll_damage() + 10
            print(f"{self.name} uses Power Strike for {dmg} damage!")
            target.receive_attack(dmg)
        elif choice == "2":
            self.heal(20)
        else:
            print("Invalid ability choice.")


class Mage(Character):
    """
    Mage: glass cannon.
    Abilities:
      1) Fireball — high random damage (20-45)
      2) Arcane Shield — block the next incoming hit
    """
    def __init__(self, name: str):
        super().__init__(name, health=100, atk_min=24, atk_max=36)
        self.block_next = False

    def ability_menu(self) -> List[str]:
        return ["Fireball (high random damage)", "Arcane Shield (block next hit)"]

    def use_ability(self, choice: str, target: Character) -> None:
        if choice == "1":
            dmg = random.randint(20, 45)
            print(f"{self.name} hurls a Fireball for {dmg} damage!")
            target.receive_attack(dmg)
        elif choice == "2":
            self.block_next = True
            print(f"{self.name} conjures an Arcane Shield!")
        else:
            print("Invalid ability choice.")

    def receive_attack(self, dmg: int) -> None:
        if self.block_next:
            print(f"{self.name}'s Arcane Shield blocks the attack!")
            self.block_next = False
            return
        super().receive_attack(dmg)


class Archer(Character):
    """
    Archer: mobile ranged attacker.
    Abilities:
      1) Quick Shot — two arrows (second is lighter with a small flat bonus)
      2) Evade — 80% chance to dodge the next incoming hit
    """
    def __init__(self, name: str):
        super().__init__(name, health=110, atk_min=16, atk_max=26)
        self.evade_next = False

    def ability_menu(self) -> List[str]:
        return ["Quick Shot (double arrows)", "Evade (80% dodge next hit)"]

    def use_ability(self, choice: str, target: Character) -> None:
        if choice == "1":
            first = self.roll_damage()
            second = max(1, self.roll_damage() // 2 + 5)
            total = first + second
            print(f"{self.name} uses Quick Shot! Arrows hit for {first} and {second} (total {total}).")
            target.receive_attack(total)
        elif choice == "2":
            self.evade_next = True
            print(f"{self.name} prepares to Evade the next attack!")
        else:
            print("Invalid ability choice.")

    def receive_attack(self, dmg: int) -> None:
        if self.evade_next:
            if random.random() < 0.8:
                print(f"{self.name} evades the attack!")
                self.evade_next = False
                return
            else:
                print(f"{self.name} tried to evade but failed!")
                self.evade_next = False
        super().receive_attack(dmg)


class Paladin(Character):
    """
    Paladin: resilient holy warrior.
    Abilities:
      1) Holy Strike — base roll + radiant damage (6-12)
      2) Divine Shield — block the next incoming hit
    """
    def __init__(self, name: str):
        super().__init__(name, health=130, atk_min=17, atk_max=27)
        self.block_next = False

    def ability_menu(self) -> List[str]:
        return ["Holy Strike (bonus radiant damage)", "Divine Shield (block next hit)"]

    def use_ability(self, choice: str, target: Character) -> None:
        if choice == "1":
            base = self.roll_damage()
            radiant = random.randint(6, 12)
            dmg = base + radiant
            print(f"{self.name} smites with Holy Strike! Base {base} + Radiant {radiant} = {dmg}")
            target.receive_attack(dmg)
        elif choice == "2":
            self.block_next = True
            print(f"{self.name} raises a Divine Shield!")
        else:
            print("Invalid ability choice.")

    def receive_attack(self, dmg: int) -> None:
        if self.block_next:
            print(f"{self.name}'s Divine Shield blocks the attack!")
            self.block_next = False
            return
        super().receive_attack(dmg)


# =========================
# Enemy
# =========================
class EvilWizard(Character):
    """
    Evil Wizard: regenerates each turn and occasionally casts a stronger spell.
    """
    def __init__(self, name: str = "The Dark Wizard"):
        super().__init__(name, health=150, atk_min=12, atk_max=20)

    def regenerate(self, amount: int = 5) -> None:
        """Regenerate a small amount of health at the start of the wizard's turn."""
        if not self.is_alive():
            return
        before = self.health
        self.health = min(self.max_health, self.health + amount)
        gained = self.health - before
        if gained > 0:
            print(f"{self.name} regenerates {gained} HP! ({self.health}/{self.max_health})")

    def take_turn(self, target: Character) -> None:
        """
        Wizard action:
            - 20% chance to cast Shadow Blast (22-32 dmg)
            - Otherwise, normal attack
        """
        if random.random() < 0.2:
            dmg = random.randint(22, 32)
            print(f"{self.name} casts Shadow Blast for {dmg} damage!")
            target.receive_attack(dmg)
        else:
            self.attack(target)


# =========================
# I/O Helpers
# =========================
def prompt_choice(prompt: str, valid: Tuple[str, ...]) -> str:
    """Prompt until user enters a valid choice."""
    choice = input(prompt).strip()
    while choice not in valid:
        print("Invalid choice. Try again.")
        choice = input(prompt).strip()
    return choice


def create_character() -> Character:
    """Interactive character creation with four class options."""
    print("Choose your character class:")
    print("1) Warrior")
    print("2) Mage")
    print("3) Archer")
    print("4) Paladin")
    cls_choice = prompt_choice("Enter 1-4: ", ("1", "2", "3", "4"))
    name = input("Enter your character's name: ").strip() or "Hero"

    return {
        "1": Warrior,
        "2": Mage,
        "3": Archer,
        "4": Paladin
    }[cls_choice](name)


# =========================
# Battle Loop
# =========================
def battle(player: Character, wizard: EvilWizard) -> None:
    """Main turn-based loop until either the player or wizard falls."""
    print("\n=== BATTLE START ===")
    player.display_stats()
    wizard.display_stats()

    while player.is_alive() and wizard.is_alive():
        # ----- Player turn -----
        print("\n--- Your Turn ---")
        print("1) Attack")
        print("2) Use Special Ability")
        print("3) Heal")
        print("4) View Stats")
        choice = prompt_choice("Choose 1-4: ", ("1", "2", "3", "4"))

        if choice == "1":
            player.attack(wizard)
        elif choice == "2":
            abilities = player.ability_menu()
            if abilities:
                print("\nChoose an ability:")
                for i, label in enumerate(abilities, start=1):
                    print(f"{i}) {label}")
                ab = prompt_choice("Ability #: ", tuple(str(i) for i in range(1, len(abilities) + 1)))
                player.use_ability(ab, wizard)
            else:
                print("No abilities available for this class.")
        elif choice == "3":
            player.heal(25)
        elif choice == "4":
            player.display_stats()
            wizard.display_stats()

        # Early stop if wizard fell from player's action
        if not wizard.is_alive() or not player.is_alive():
            break

        # ----- Wizard turn -----
        print("\n--- Wizard's Turn ---")
        wizard.regenerate(5)
        wizard.take_turn(player)

    # ----- End of battle -----
    print("\n=== BATTLE END ===")
    if player.is_alive() and not wizard.is_alive():
        print(f"🏆 Victory! {player.name} defeated {wizard.name}.")
    elif wizard.is_alive() and not player.is_alive():
        print(f"💀 Defeat... {wizard.name} has slain {player.name}.")
    else:
        print("It’s a draw! Both fell in battle.")


def main():
    """Entry point: character creation, then battle."""
    player = create_character()
    wizard = EvilWizard()
    battle(player, wizard)


if __name__ == "__main__":
    main()
