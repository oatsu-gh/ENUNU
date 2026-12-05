#!/usr/bin/env python3
# Copyright (c) 2022 oatsu
"""
母音の発声タイミングを調整する。
ノート開始位置にぴったり合わせるではなく、波音リツDB Ver.2 の中央値を用いる。
"""
from argparse import ArgumentParser
from copy import deepcopy
from pprint import pprint

import utaupy
from utaupy.label import Label, Phoneme

# 母音がどのくらい遅れて発声されるかとか
TIMING_DICT = {
    'GlottalStop': 14.3,
    'Edge': 21.0,
    'b': 6.6,
    'by': 6.3,
    'ch': 12.0,
    'd': 6.6,
    'dy': 6.3,
    'f': 8.1,
    'fy': 11.3,
    'g': 7.4,
    'gy': 14.0,
    'h': 6.3,
    'hy': 2.2,
    'j': 9.7,
    'k': 2.9,
    'ky': 2.3,
    'm': 5.6,
    'my': 2.6,
    'n': 5.3,
    'ny': 10.0,
    'p': 6.4,
    'py': 1.7,
    'r': 10.2,
    'ry': 15.0,
    's': 3.8,
    'sh': 9.5,
    't': 2.3,
    'ts': 13.0,
    'ty': 0.5,
    'w': 15.9,
    'y': 27.8,
    'z': 9.0,
    'a': -5.2,
    'i': -5.3,
    'u': -5.8,
    'e': -5.9,
    'o': -8.0,
    'N': -0.6
}


def load_full_score_label_as_hint_label(path_full_label):
    lab = utaupy.label.load(path_full_label)
    for ph in lab:
        ph.symbol = ph.symbol[0]
    return lab


def snap_timing_to_score(mono_timing_label: Label,
                         hint_score_label: Label) -> Label:
    """タイミングラベルの母音開始位置を楽譜に合わせる。
    直前の
    """
    mono_timing_label = deepcopy(mono_timing_label)
    if len(mono_timing_label) != len(hint_score_label):
        raise ValueError(
            f'timingラベルの音素数({len(mono_timing_label)})とscoreラベルの音素数({len(hint_score_label)})が一致しません。')

    for timing_ph, prev_timing_ph, hint_ph, prev_hint_ph in zip(
        mono_timing_label[1:], mono_timing_label[:-1],
        hint_score_label[1:], hint_score_label[:-1]
    ):
        print('----------------------')
        print(prev_timing_ph)
        if (prev_hint_ph.symbol, hint_ph.symbol) == ('c', 'v'):
            prev_consonant_duration = prev_timing_ph.duration
            timing_ph.start = hint_ph.start + \
                round(10000 * TIMING_DICT.get(prev_timing_ph.symbol, 0))
            prev_timing_ph.end = hint_ph.start
            prev_timing_ph.start = prev_timing_ph.end - prev_consonant_duration
        elif (prev_hint_ph.symbol, hint_ph.symbol) in [('v', 'v'), ('p', 'v')]:
            timing_ph.start = hint_ph.start + \
                round(10000 * TIMING_DICT.get(timing_ph.symbol, 0))
            prev_timing_ph.end = hint_ph.start
        print(prev_hint_ph)
        print(prev_timing_ph)
    return mono_timing_label


def repair_label(path_label, time_unit=50000):
    """発声開始時刻が直前のノートの発声開始時刻より早くなっている音素を直す。
    """
    label = utaupy.label.load(path_label)
    previous_start = label[0].start
    for phoneme in label:
        current_start = phoneme.start
        phoneme.start = max(previous_start + time_unit, current_start)
        previous_start = current_start
    label.write(path_label)


def test():
    path_mono_timing = input('path_mono_timing: ').strip('"')
    path_full_score = input('path_full_score: ').strip('"')
    result_mono_timing = snap_timing_to_score(
        utaupy.label.load(path_mono_timing),
        load_full_score_label_as_hint_label(path_full_score)
    )
    result_mono_timing.write(path_mono_timing.replace('.lab', '_result.lab'))


def main(path_mono_timing, path_full_score):
    mono_timing_label = utaupy.label.load(path_mono_timing)
    mono_timing_label.write(path_mono_timing.replace('.lab', '.lab.bak'))
    result_mono_timing = snap_timing_to_score(
        mono_timing_label,
        load_full_score_label_as_hint_label(path_full_score)
    )
    result_mono_timing.write(path_mono_timing)
    # repair_label(path_mono_timing)


if __name__ == "__main__":
    print('timing_correcter_for_ritsu.py------------------------------------')
    parser = ArgumentParser()
    parser.add_argument('--mono_timing', help='発声タイミングの情報を持った音素ラベルファイルのパス')
    parser.add_argument('--full_score', help='楽譜の時刻情報を持ったHTSフルラベルファイルのパス')
    # 使わない引数は無視
    args, _ = parser.parse_known_args()
    # 実行引数を渡して処理
    main(args.mono_timing, args.full_score)
    print('-------------------------------------------------------')
