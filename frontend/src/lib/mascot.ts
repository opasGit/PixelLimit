import { useEffect, useState } from 'react';

export type MoodKey = 'happy' | 'chill' | 'tired' | 'worried' | 'dead';

export type MascotFrame = string[];

const happy0: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLWWLLLLWWLLBD..',
  '...DLLWELLLLWELLBD..',
  '...DLLWWLLLLWWLLBD..',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLMMMMMMLLBBD..',
  '....DLLLMmmmMLBBD...',
  '.....DLLLMMMLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
];

const happy1: MascotFrame = [
  '..........T.........',
  '.........TAT........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD..S..',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLWWLLLLWWLLBD..',
  '...DLLWELLLLWELLBD..',
  '.S.DLLWWLLLLWWLLBD..',
  '...DLLLLrrLLrLLLBD..',
  '...DLLMMMMMMMMLBBD..',
  '....DLMmmmmmmMBBD...',
  '.....DLLMMMMLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '.......DD...DD......',
  '......D.......D.....',
];

const chill0: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLEELLLLEELLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLMMMMLLLBBD..',
  '....DLLLLLLLLLBBD...',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
];

const chill1: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLEELLLLEELLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLMMMMLLLBBD..',
  '....DLLLLLLLLLBBD...',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
];

const tired0: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '.........DBD........',
  '.......DDLLBDD......',
  '.....DDLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLL~~~LLL~~~LBD..',
  '...DLLEEELLLEEELBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLMMMMLLLLBD..',
  '....DLLLLLLLLLBBD...',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '........D...D.......',
  '.......D.....D......',
];

const tired1: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '.........DBD........',
  '.......DDLLBDD......',
  '.....DDLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLL---LLL---LBD..',
  '...DLLEEELLLEEELBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLMMMMMMLLBD..',
  '...DLLLMmmmmmMLLBD..',
  '....DLLMmmmmmMLBBD..',
  '.....DLLMMMMMLBBD...',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '........D...D.......',
  '.......D.....D......',
];

const worried0: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLWWWLLLLWWWLBD..',
  '...DLWEWLLLLWEWLBD..',
  '...DLWWWLLLLWWWLB~..',
  '...DLLLLLLLLLLLBB~..',
  '...DLLLLMMMMLLLBB~..',
  '....DLLLLLLLLLBBD~..',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
];

const worried1: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLWWWLLLLWWWLBD..',
  '...DLWEWLLLLWEWLBD..',
  '...DLWWWLLLLWWWLBD..',
  '...DLLLLLLLLLLLBB~..',
  '...DLLLLOOOOLLLBB~~.',
  '....DLLLLLLLLLBBD.~.',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
];

const dead0: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLxLxLLLLxLxLBD..',
  '...DLLxLLLLLLxLLBD..',
  '...DLxLxLLLLxLxLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLMMMMMMLLLBD..',
  '....DLLMmmmmMLLBD...',
  '.....DLLmmmmLBBD....',
  '......DDmmmBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
];

const dead1: MascotFrame = [
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLxLxLLLLxLxLBD..',
  '...DLLxLLLLLLxLLBD..',
  '...DLxLxLLLLxLxLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLMMMMMMLLLBD..',
  '....DLLMmmmmMLLBD...',
  '.....DLLMmmmLBBD....',
  '......DDLmmBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
];

export const MASCOT_FRAMES: Record<MoodKey, [MascotFrame, MascotFrame]> = {
  happy:   [happy0,   happy1],
  chill:   [chill0,   chill1],
  tired:   [tired0,   tired1],
  worried: [worried0, worried1],
  dead:    [dead0,    dead1],
};

export function getMood(pct: number): MoodKey {
  if (pct >= 75) return 'happy';
  if (pct >= 50) return 'chill';
  if (pct >= 25) return 'tired';
  if (pct >= 10) return 'worried';
  return 'dead';
}

export function usePixelFrame(speed = 1): number {
  const [frame, setFrame] = useState(0);
  useEffect(() => {
    const ms = Math.max(80, 600 / speed);
    const id = setInterval(() => setFrame((f) => (f + 1) % 2), ms);
    return () => clearInterval(id);
  }, [speed]);
  return frame;
}
