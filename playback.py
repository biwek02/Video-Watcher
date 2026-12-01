from dataclasses import dataclass

@dataclass
class Playback:
    repeats: int = 1
    rounds: int = 1
    index: int = 0
    play: int = 1
    round: int = 1

    def advance(self, size, repeat=True):
        if repeat and self.play < self.repeats:
            self.play += 1
            return True
        self.play = 1
        self.index += 1
        if self.index >= size:
            self.index = 0
            self.round += 1
        return self.round <= self.rounds
