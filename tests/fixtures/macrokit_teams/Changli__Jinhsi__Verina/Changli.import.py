from src.char.Changli import Changli as NativeChangli
from src.combat.MacroKit import MacroKit


class Changli(MacroKit, NativeChangli):
    def do_perform(self):
        self.macro_wait(0.1)
        self.switch_next_char()
