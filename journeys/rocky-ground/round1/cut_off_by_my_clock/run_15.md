# Ground 15: code error

After 65 s: 84 % of the way done, 1.4 m left. No rock, hole or loose stone was touched in the last two seconds. Most lean 8 deg. Error: my code computed too long without moving

```
   0.0 s  look() -> {me: [0.03, 0.01, 0.0], seen: 78 % of the map}
   0.0 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: 0.3, falling_ahead_deg_s: -2.5, falling_left_deg_s: 4.7, turning: 0.034, knee_left: -16.6, knee_right: -3.8, ankle_left: 0.6, ankle_right: 10.7, foot_in_air: none}
   0.0 s  NOTE eyes: I see the orange pole, too far to measure
   0.0 s  arms(left=[0.2, 0.35, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.35, 0.0, 0.3, 0.0, 0.0, 0.0])
   0.0 s  hands(0.5, 0.5)
   0.0 s  where() -> {x: 0.02, y: 0.004, heading: 0.007, seconds: 0}
   0.0 s  steps(lift=0.12, period=1.1, crouch=0)
   0.5 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: 0.5, falling_ahead_deg_s: -0.8, falling_left_deg_s: -5.6, turning: 0.002, knee_left: -14.2, knee_right: -3, ankle_left: 1.2, ankle_right: 11.1, foot_in_air: none}
   0.5 s  look() -> {me: [-0.01, 0.02, 0.0], seen: 78 % of the map}
   0.5 s  where() -> {x: 0.014, y: 0.014, heading: 0.011, seconds: 0.5}
   1.0 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 0.8, falling_ahead_deg_s: 4.9, falling_left_deg_s: -0.1, turning: 0.005, knee_left: -15.2, knee_right: 0, ankle_left: 0.4, ankle_right: 12.6, foot_in_air: none}
   1.0 s  look() -> {me: [0.01, 0.02, 0.02], seen: 78 % of the map}
   1.0 s  where() -> {x: -0.018, y: 0, heading: 0.009, seconds: 1}
   1.0 s  NOTE legs: first careful steps
   1.0 s  foot_height(0, 0)
   1.0 s  walk(0.15, 0, 0)
   1.5 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 0.9, falling_ahead_deg_s: -13.9, falling_left_deg_s: -5.6, turning: -0.057, knee_left: -13.2, knee_right: -5.7, ankle_left: 10.3, ankle_right: 12.4, foot_in_air: left}
   1.5 s  look() -> {me: [0.02, 0.0, -0.01], seen: 78 % of the map}
   1.5 s  where() -> {x: -0.009, y: 0.012, heading: 0.015, seconds: 1.5}
   1.7 s  NOTE Arms out: catching my balance
   1.7 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
   2.0 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: 1.2, falling_ahead_deg_s: -14.9, falling_left_deg_s: 3.2, turning: -0.123, knee_left: -27.7, knee_right: -3.6, ankle_left: -0, ankle_right: 1.2, foot_in_air: right}
   2.0 s  look() -> {me: [0.0, -0.02, 0.03], seen: 77 % of the map}
   2.0 s  where() -> {x: -0.011, y: -0.023, heading: 0.021, seconds: 2}
   2.3 s  NOTE legs: usual lean 3/-0 deg, tremble 51 deg/s, now crossing
   ... 637 lines left out ...
  56.0 s  look() -> {me: [5.97, -0.04, 0.16], seen: 80 % of the map}
  56.0 s  where() -> {x: 5.96, y: -0.045, heading: 0.183, seconds: 56}
  56.0 s  foot_height(0, 0)
  56.0 s  walk(0, 0.2, 0)
  56.2 s  foot_height(0, 0.016)
  56.2 s  walk(0, 0, 0)
  56.5 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: -0.4, falling_ahead_deg_s: -0.1, falling_left_deg_s: -10.3, turning: -0.053, knee_left: -24, knee_right: -7.3, ankle_left: 16.3, ankle_right: 13, foot_in_air: left}
  56.5 s  look() -> {me: [5.96, -0.06, 0.17], seen: 81 % of the map}
  56.5 s  where() -> {x: 5.98, y: -0.074, heading: 0.163, seconds: 56.5}
  56.5 s  stand()
  56.9 s  walk(0, 0.2, 0)
  57.0 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: 1.1, falling_ahead_deg_s: -22, falling_left_deg_s: -10.4, turning: 0.284, knee_left: -35.5, knee_right: -3.6, ankle_left: -13.2, ankle_right: 6.9, foot_in_air: right}
  57.0 s  look() -> {me: [5.92, -0.07, 0.16], seen: 81 % of the map}
  57.0 s  where() -> {x: 5.92, y: -0.085, heading: 0.155, seconds: 57}
  57.1 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  57.1 s  foot_height(0, 0)
  57.2 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  57.3 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  57.4 s  NOTE Arms out: catching my balance
  57.4 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  57.5 s  feel() -> {lean_ahead_deg: 1.8, lean_left_deg: 1.2, falling_ahead_deg_s: -27.1, falling_left_deg_s: -1.4, turning: -0.248, knee_left: -9.5, knee_right: -17.4, ankle_left: 10.9, ankle_right: 7.8, foot_in_air: left}
  57.5 s  look() -> {me: [5.9, -0.07, 0.12], seen: 79 % of the map}
  57.5 s  where() -> {x: 5.92, y: -0.075, heading: 0.13, seconds: 57.5}
  58.0 s  feel() -> {lean_ahead_deg: 2.6, lean_left_deg: 0.9, falling_ahead_deg_s: -19.9, falling_left_deg_s: 2.2, turning: 0.16, knee_left: -20.5, knee_right: -6.2, ankle_left: -1.2, ankle_right: 14.2, foot_in_air: right}
  58.0 s  look() -> {me: [5.94, -0.07, 0.16], seen: 77 % of the map}
  58.0 s  where() -> {x: 5.93, y: -0.054, heading: 0.175, seconds: 58}
  58.0 s  NOTE legs: stuck here again, looking for another way
  58.0 s  walk(0, 0, 0.3)
  58.1 s  walk(0.15, 0, 0.3)
  58.2 s  walk(0, 0, 0.3)
  58.3 s  foot_height(0, 0.022)
  58.4 s  foot_height(0, 0)
  58.4 s  walk(0.15, 0, 0.3)
  58.5 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: 0.2, falling_ahead_deg_s: -48, falling_left_deg_s: 6.1, turning: 0.235, knee_left: -4.8, knee_right: -5.3, ankle_left: 16.5, ankle_right: 23.2, foot_in_air: left}
  58.5 s  look() -> {me: [5.96, -0.08, 0.19], seen: 75 % of the map}
  58.5 s  where() -> {x: 5.94, y: -0.083, heading: 0.198, seconds: 58.5}
  58.5 s  walk(0, 0, 0.3)
  58.6 s  walk(0.15, 0, 0.3)
  59.0 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: 0.7, falling_ahead_deg_s: -3.2, falling_left_deg_s: -1.4, turning: 0.543, knee_left: -24.5, knee_right: -7.1, ankle_left: -10.2, ankle_right: 0, foot_in_air: right}
  59.0 s  look() -> {me: [5.9, -0.09, 0.33], seen: 79 % of the map}
  59.0 s  where() -> {x: 5.89, y: -0.096, heading: 0.337, seconds: 59}
  59.3 s  foot_height(0, 0.024)
  59.3 s  walk(0, 0, 0.3)
  59.4 s  foot_height(0, 0)
  59.4 s  walk(0.15, 0, 0.3)
  59.5 s  feel() -> {lean_ahead_deg: 3.3, lean_left_deg: -0.2, falling_ahead_deg_s: 36.7, falling_left_deg_s: 11.5, turning: 0.625, knee_left: 0.2, knee_right: -20.5, ankle_left: 0.2, ankle_right: -0.8, foot_in_air: left}
  59.5 s  look() -> {me: [5.96, -0.18, 0.51], seen: 76 % of the map}
  59.5 s  where() -> {x: 5.98, y: -0.186, heading: 0.49, seconds: 59.5}
  59.5 s  foot_height(0, 0.023)
  59.5 s  walk(0, 0, 0.3)
  59.6 s  foot_height(0, 0)
  59.6 s  walk(0.15, 0, 0.234)
  59.7 s  foot_height(0, 0.022)
  59.7 s  walk(0, 0, 0.219)
  59.8 s  foot_height(0, 0)
  59.8 s  walk(0.15, 0, 0.24)
  59.9 s  walk(0.15, 0, 0.194)
  60.0 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.8, falling_ahead_deg_s: 48.6, falling_left_deg_s: 4.6, turning: 0.192, knee_left: -11.7, knee_right: -0.8, ankle_left: 21, ankle_right: 9.9, foot_in_air: right}
  60.0 s  look() -> {me: [5.98, -0.15, 0.62], seen: 76 % of the map}
  60.0 s  where() -> {x: 5.98, y: -0.166, heading: 0.616, seconds: 60}
  60.0 s  walk(0, 0, 0.163)
  60.2 s  walk(0.15, 0, -0.3)
  60.5 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: 0.6, falling_ahead_deg_s: 27.1, falling_left_deg_s: -10.2, turning: 0.022, knee_left: -11.8, knee_right: -2.3, ankle_left: -0.9, ankle_right: 17.4, foot_in_air: left}
  60.5 s  look() -> {me: [5.96, -0.2, 0.72], seen: 76 % of the map}
  60.5 s  where() -> {x: 5.97, y: -0.182, heading: 0.717, seconds: 60.5}
  60.6 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  60.7 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  60.8 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  60.9 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.0 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 0, falling_ahead_deg_s: 17.1, falling_left_deg_s: 14.2, turning: -0.089, knee_left: -8.9, knee_right: -15.8, ankle_left: 15.9, ankle_right: -0.3, foot_in_air: right}
  61.0 s  look() -> {me: [5.97, -0.16, 0.65], seen: 77 % of the map}
  61.0 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.0 s  where() -> {x: 5.96, y: -0.195, heading: 0.639, seconds: 61}
  61.1 s  arms(left=[0.2, 0.52, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.52, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.2 s  arms(left=[0.2, 0.49, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.49, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.3 s  arms(left=[0.2, 0.46, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.46, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.4 s  arms(left=[0.2, 0.43, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.43, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.5 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: 0.5, falling_ahead_deg_s: 35.5, falling_left_deg_s: -5.5, turning: -0.254, knee_left: -15.6, knee_right: -18.3, ankle_left: -5.6, ankle_right: 16.7, foot_in_air: none}
  61.5 s  look() -> {me: [5.97, -0.17, 0.55], seen: 78 % of the map}
  61.5 s  arms(left=[0.2, 0.4, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.4, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.5 s  where() -> {x: 5.98, y: -0.187, heading: 0.55, seconds: 61.5}
  61.6 s  arms(left=[0.2, 0.37, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.37, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.7 s  arms(left=[0.2, 0.34, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.34, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.7 s  foot_height(0, 0.023)
  61.8 s  NOTE Arms out: catching my balance
  61.8 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.8 s  foot_height(0, 0)
  62.0 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: 0, falling_ahead_deg_s: -3.9, falling_left_deg_s: 3.5, turning: -0.54, knee_left: 2.4, knee_right: -37.2, ankle_left: 0.6, ankle_right: -10.8, foot_in_air: left}
  62.0 s  look() -> {me: [5.98, -0.12, 0.33], seen: 79 % of the map}
  62.0 s  where() -> {x: 5.96, y: -0.118, heading: 0.351, seconds: 62}
  62.0 s  walk(0, 0, -0.3)
  62.1 s  walk(0.15, 0, -0.3)
  62.2 s  walk(0, 0, -0.3)
  62.5 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: 1.1, falling_ahead_deg_s: -45.8, falling_left_deg_s: -4.9, turning: -0.369, knee_left: -21.1, knee_right: -15, ankle_left: -1.9, ankle_right: 10.6, foot_in_air: right}
  62.5 s  look() -> {me: [5.99, -0.03, 0.22], seen: 81 % of the map}
  62.5 s  where() -> {x: 6, y: -0.041, heading: 0.213, seconds: 62.5}
  63.0 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 1.6, falling_ahead_deg_s: -52.3, falling_left_deg_s: -7.5, turning: -0.54, knee_left: 1.8, knee_right: -26.9, ankle_left: 23.5, ankle_right: 7.9, foot_in_air: left}
  63.0 s  look() -> {me: [5.98, -0.04, 0.05], seen: 79 % of the map}
  63.0 s  where() -> {x: 5.98, y: -0.056, heading: 0.049, seconds: 63}
  63.5 s  feel() -> {lean_ahead_deg: 2.6, lean_left_deg: 0.3, falling_ahead_deg_s: -14.5, falling_left_deg_s: -3.8, turning: -0.566, knee_left: -22.5, knee_right: -2.8, ankle_left: -2.4, ankle_right: 13.4, foot_in_air: right}
  63.5 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: 0.2, falling_ahead_deg_s: -44.1, falling_left_deg_s: -0.9, turning: -0.446, knee_left: -25.1, knee_right: -2.3, ankle_left: -1.5, ankle_right: 14.9, foot_in_air: right}
  63.5 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0.3, falling_ahead_deg_s: -48.3, falling_left_deg_s: 8.8, turning: -0.316, knee_left: -27.9, knee_right: -2.6, ankle_left: -2.5, ankle_right: 17.1, foot_in_air: right}
  63.5 s  look() -> {me: [5.98, -0.01, -0.06], seen: 77 % of the map}
  63.5 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0.3, falling_ahead_deg_s: -49.8, falling_left_deg_s: 7, turning: -0.291, knee_left: -27.6, knee_right: -2.4, ankle_left: -3.1, ankle_right: 16.5, foot_in_air: right}
  63.5 s  where() -> {x: 5.96, y: -0.013, heading: -0.068, seconds: 63.5}
  63.5 s  feel() -> {lean_ahead_deg: -0, lean_left_deg: 0.5, falling_ahead_deg_s: -39.5, falling_left_deg_s: 9.9, turning: -0.309, knee_left: -29.2, knee_right: -4.5, ankle_left: -3.6, ankle_right: 16.5, foot_in_air: right}
  63.5 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: 0.6, falling_ahead_deg_s: -29, falling_left_deg_s: 4.7, turning: -0.299, knee_left: -29.9, knee_right: -5.4, ankle_left: -4.8, ankle_right: 16.4, foot_in_air: right}
  63.6 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 0.6, falling_ahead_deg_s: -28.2, falling_left_deg_s: -0.9, turning: -0.504, knee_left: -28.6, knee_right: -4.5, ankle_left: -5.8, ankle_right: 14.5, foot_in_air: right}
  63.6 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: 0.6, falling_ahead_deg_s: -7.5, falling_left_deg_s: -0.5, turning: -0.266, knee_left: -31, knee_right: -1.4, ankle_left: -9.6, ankle_right: 13.6, foot_in_air: right}
  63.6 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.5, falling_ahead_deg_s: 2.9, falling_left_deg_s: -8.5, turning: -0.422, knee_left: -33.4, knee_right: 0.7, ankle_left: -10.5, ankle_right: 11.2, foot_in_air: right}
  63.6 s  look() -> {me: [5.97, -0.01, -0.11], seen: 80 % of the map}
  63.6 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.5, falling_ahead_deg_s: 3.8, falling_left_deg_s: -13, turning: -0.396, knee_left: -32.5, knee_right: -0.1, ankle_left: -11.1, ankle_right: 11.6, foot_in_air: right}
  63.6 s  where() -> {x: 5.95, y: -0.003, heading: -0.107, seconds: 63.6}
  63.6 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.3, falling_ahead_deg_s: -2.2, falling_left_deg_s: -9.1, turning: -0.396, knee_left: -35.4, knee_right: 1.2, ankle_left: -11.3, ankle_right: 10, foot_in_air: none}
  63.6 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: 0.1, falling_ahead_deg_s: 0.1, falling_left_deg_s: -10, turning: -0.303, knee_left: -35.6, knee_right: 3.1, ankle_left: -10.3, ankle_right: 11, foot_in_air: none}
  63.7 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: -0.1, falling_ahead_deg_s: 7.5, falling_left_deg_s: -11.5, turning: -0.223, knee_left: -34.5, knee_right: 3.8, ankle_left: -10.8, ankle_right: 11.9, foot_in_air: none}
  63.7 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: -0.4, falling_ahead_deg_s: 15, falling_left_deg_s: -17.9, turning: -0.474, knee_left: -30.8, knee_right: 4.2, ankle_left: -9.4, ankle_right: 11.2, foot_in_air: none}
  63.7 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: -0.7, falling_ahead_deg_s: 17.8, falling_left_deg_s: -5.6, turning: -0.314, knee_left: -26.2, knee_right: 1.2, ankle_left: -8.6, ankle_right: 12.9, foot_in_air: left}
  63.7 s  look() -> {me: [5.97, -0.04, -0.13], seen: 80 % of the map}
  63.7 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: -0.7, falling_ahead_deg_s: 15, falling_left_deg_s: -5.1, turning: -0.311, knee_left: -26.8, knee_right: 1.5, ankle_left: -8.5, ankle_right: 13.6, foot_in_air: left}
  63.7 s  where() -> {x: 5.97, y: -0.039, heading: -0.135, seconds: 63.7}
  63.7 s  feel() -> {lean_ahead_deg: -1.1, lean_left_deg: -0.7, falling_ahead_deg_s: 3.9, falling_left_deg_s: 7.7, turning: -0.012, knee_left: -19.7, knee_right: -11, ankle_left: -6.8, ankle_right: 9.5, foot_in_air: left}
  63.7 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: -0.7, falling_ahead_deg_s: 19, falling_left_deg_s: -4, turning: -0.245, knee_left: -15.5, knee_right: -20.5, ankle_left: -5.6, ankle_right: 4.2, foot_in_air: left}
  63.8 s  feel() -> {lean_ahead_deg: -0.4, lean_left_deg: -0.8, falling_ahead_deg_s: 21.1, falling_left_deg_s: -5.3, turning: -0.313, knee_left: -12, knee_right: -22, ankle_left: -5.2, ankle_right: 2.1, foot_in_air: left}
  63.8 s  feel() -> {lean_ahead_deg: 0.1, lean_left_deg: -0.8, falling_ahead_deg_s: 31.9, falling_left_deg_s: 1.2, turning: -0.265, knee_left: -10.9, knee_right: -18.2, ankle_left: -3.9, ankle_right: 1.1, foot_in_air: left}
  63.8 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: -0.7, falling_ahead_deg_s: 25.7, falling_left_deg_s: 4.4, turning: -0.268, knee_left: -12.6, knee_right: -16.7, ankle_left: -4.8, ankle_right: -0.5, foot_in_air: left}
  63.8 s  look() -> {me: [5.98, -0.04, -0.14], seen: 80 % of the map}
  63.8 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: -0.7, falling_ahead_deg_s: 24.8, falling_left_deg_s: 3.9, turning: -0.281, knee_left: -12.9, knee_right: -15.3, ankle_left: -4, ankle_right: -0.2, foot_in_air: left}
  63.8 s  where() -> {x: 5.97, y: -0.056, heading: -0.148, seconds: 63.8}
  63.8 s  feel() -> {lean_ahead_deg: 1.1, lean_left_deg: -0.6, falling_ahead_deg_s: 10.7, falling_left_deg_s: 3.2, turning: -0.261, knee_left: -13.5, knee_right: -14.7, ankle_left: -4.5, ankle_right: -0.9, foot_in_air: left}
  63.8 s  feel() -> {lean_ahead_deg: 1.2, lean_left_deg: -0.5, falling_ahead_deg_s: 8.5, falling_left_deg_s: 5.2, turning: -0.269, knee_left: -15.2, knee_right: -15.2, ankle_left: -4.6, ankle_right: -1, foot_in_air: left}
  63.9 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: -0.4, falling_ahead_deg_s: 16.4, falling_left_deg_s: 7.1, turning: -0.348, knee_left: -14.9, knee_right: -13.9, ankle_left: -5.1, ankle_right: -1.2, foot_in_air: left}
  63.9 s  feel() -> {lean_ahead_deg: 2, lean_left_deg: -0.3, falling_ahead_deg_s: 23.7, falling_left_deg_s: 4.4, turning: -0.182, knee_left: -13.4, knee_right: -10.6, ankle_left: -4, ankle_right: 0.4, foot_in_air: left}
  63.9 s  feel() -> {lean_ahead_deg: 2.4, lean_left_deg: -0.2, falling_ahead_deg_s: 12.3, falling_left_deg_s: 3.1, turning: -0.044, knee_left: -13.9, knee_right: -9.7, ankle_left: -4, ankle_right: 1, foot_in_air: left}
  63.9 s  look() -> {me: [5.98, -0.03, -0.18], seen: 79 % of the map}
  63.9 s  feel() -> {lean_ahead_deg: 2.4, lean_left_deg: -0.2, falling_ahead_deg_s: 15.3, falling_left_deg_s: 0.8, turning: -0.033, knee_left: -14.3, knee_right: -9.7, ankle_left: -5.5, ankle_right: 1.4, foot_in_air: left}
  63.9 s  where() -> {x: 5.97, y: -0.042, heading: -0.18, seconds: 63.9}
  63.9 s  walk(0, 0, -0.293)
  63.9 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: -0.1, falling_ahead_deg_s: 12.2, falling_left_deg_s: 4.4, turning: -0.192, knee_left: -14.8, knee_right: -9.5, ankle_left: -4.1, ankle_right: 0.9, foot_in_air: left}
  63.9 s  feel() -> {lean_ahead_deg: 2.6, lean_left_deg: 0, falling_ahead_deg_s: -11.8, falling_left_deg_s: 9.5, turning: -0.515, knee_left: -15.1, knee_right: -10.1, ankle_left: -5.5, ankle_right: 1.3, foot_in_air: left}
  64.0 s  feel() -> {lean_ahead_deg: 2.4, lean_left_deg: 0.3, falling_ahead_deg_s: -8.2, falling_left_deg_s: 15, turning: -0.321, knee_left: -10, knee_right: -11.7, ankle_left: -3.3, ankle_right: 2.7, foot_in_air: left}
  64.0 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: 0.7, falling_ahead_deg_s: -14.3, falling_left_deg_s: 26.5, turning: -0.449, knee_left: -3.3, knee_right: -14.3, ankle_left: -1.4, ankle_right: 2, foot_in_air: left}
  64.0 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: 1.1, falling_ahead_deg_s: -9.9, falling_left_deg_s: 10.4, turning: -0.277, knee_left: -0.6, knee_right: -21.9, ankle_left: 8.7, ankle_right: 1.1, foot_in_air: left}
  64.0 s  look() -> {me: [5.98, -0.04, -0.23], seen: 77 % of the map}
  64.0 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: 1.1, falling_ahead_deg_s: -12.2, falling_left_deg_s: 11.2, turning: -0.327, knee_left: -2, knee_right: -21.1, ankle_left: 8.4, ankle_right: 1, foot_in_air: left}
  64.0 s  where() -> {x: 5.97, y: -0.048, heading: -0.229, seconds: 64}
  64.0 s  walk(0, 0, -0.219)
  64.0 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 1.3, falling_ahead_deg_s: -43.2, falling_left_deg_s: -2.3, turning: -0.403, knee_left: 2.2, knee_right: -31.5, ankle_left: 13.1, ankle_right: -0.2, foot_in_air: left}
  64.0 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: 1.2, falling_ahead_deg_s: -49.6, falling_left_deg_s: -5.3, turning: -0.593, knee_left: 1.9, knee_right: -37.5, ankle_left: 14.1, ankle_right: -4.4, foot_in_air: left}
  64.1 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: 1.1, falling_ahead_deg_s: -31, falling_left_deg_s: -10.9, turning: -0.738, knee_left: -3, knee_right: -38.2, ankle_left: 10.5, ankle_right: -9.8, foot_in_air: left}
  64.1 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: 0.9, falling_ahead_deg_s: -38.6, falling_left_deg_s: -5.3, turning: -0.723, knee_left: -10.1, knee_right: -33.3, ankle_left: 8.9, ankle_right: -9.9, foot_in_air: left}
  64.1 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: 0.9, falling_ahead_deg_s: -28.6, falling_left_deg_s: 5, turning: -0.599, knee_left: -15, knee_right: -30.6, ankle_left: 6.1, ankle_right: -10.6, foot_in_air: left}
  64.1 s  look() -> {me: [5.98, -0.05, -0.28], seen: 79 % of the map}
  64.1 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: 0.9, falling_ahead_deg_s: -28.9, falling_left_deg_s: 3.7, turning: -0.567, knee_left: -15.7, knee_right: -30.6, ankle_left: 6.6, ankle_right: -11.5, foot_in_air: left}
  64.1 s  where() -> {x: 6, y: -0.031, heading: -0.267, seconds: 64.1}
  64.1 s  walk(0, 0, -0.162)
  64.1 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 0.9, falling_ahead_deg_s: -2.6, falling_left_deg_s: 4.1, turning: -0.615, knee_left: -20.1, knee_right: -23.5, ankle_left: 6.1, ankle_right: -9.7, foot_in_air: left}
  64.1 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 0.9, falling_ahead_deg_s: 5, falling_left_deg_s: 4.4, turning: -0.409, knee_left: -23.1, knee_right: -14.3, ankle_left: 9.5, ankle_right: -6.4, foot_in_air: left}
  64.2 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.9, falling_ahead_deg_s: 14.3, falling_left_deg_s: 0.1, turning: -0.118, knee_left: -30.1, knee_right: -5.8, ankle_left: 15.1, ankle_right: -3.3, foot_in_air: left}
  64.2 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 0.8, falling_ahead_deg_s: 26.5, falling_left_deg_s: -3.3, turning: 0.037, knee_left: -36.2, knee_right: -0.2, ankle_left: 21.7, ankle_right: -1.1, foot_in_air: none}
  64.2 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: 0.6, falling_ahead_deg_s: 39.6, falling_left_deg_s: -11.4, turning: -0.229, knee_left: -33.5, knee_right: 1.1, ankle_left: 26.4, ankle_right: -0.8, foot_in_air: none}
  64.2 s  look() -> {me: [6.02, -0.01, -0.3], seen: 78 % of the map}
  64.2 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: 0.6, falling_ahead_deg_s: 40.6, falling_left_deg_s: -11.2, turning: -0.2, knee_left: -33.2, knee_right: 2.5, ankle_left: 27, ankle_right: 0.1, foot_in_air: none}
  64.2 s  where() -> {x: 6, y: -0.013, heading: -0.311, seconds: 64.2}
  64.2 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: 0.4, falling_ahead_deg_s: 16, falling_left_deg_s: -11.2, turning: -0.292, knee_left: -29.3, knee_right: 1.7, ankle_left: 29.1, ankle_right: 0.1, foot_in_air: none}
  64.2 s  feel() -> {lean_ahead_deg: 0, lean_left_deg: 0.2, falling_ahead_deg_s: 15.1, falling_left_deg_s: -2.8, turning: -0.14, knee_left: -25.4, knee_right: 2.6, ankle_left: 29.9, ankle_right: 0.2, foot_in_air: none}
  64.3 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: 0.2, falling_ahead_deg_s: 31.6, falling_left_deg_s: 1.6, turning: -0.229, knee_left: -20.1, knee_right: 1.5, ankle_left: 31.3, ankle_right: -0.3, foot_in_air: right}
  64.3 s  feel() -> {lean_ahead_deg: 1.1, lean_left_deg: 0.2, falling_ahead_deg_s: 27, falling_left_deg_s: 2.3, turning: -0.147, knee_left: -16.7, knee_right: 1.1, ankle_left: 30.2, ankle_right: 0, foot_in_air: right}
  64.3 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: 0.2, falling_ahead_deg_s: 28.4, falling_left_deg_s: 1.1, turning: -0.139, knee_left: -10, knee_right: 1.6, ankle_left: 30, ankle_right: 1.1, foot_in_air: right}
  64.3 s  look() -> {me: [6.01, 0.01, -0.32], seen: 79 % of the map}
  64.3 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: 0.2, falling_ahead_deg_s: 27.8, falling_left_deg_s: 1.1, turning: -0.157, knee_left: -10, knee_right: 0.2, ankle_left: 28.9, ankle_right: -0.6, foot_in_air: right}
  64.3 s  where() -> {x: 5.99, y: 0.016, heading: -0.325, seconds: 64.3}
  64.3 s  walk(0, 0, 0.3)
  64.3 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: 0.4, falling_ahead_deg_s: 21.4, falling_left_deg_s: 10.2, turning: -0.264, knee_left: -8.5, knee_right: 1.4, ankle_left: 27.7, ankle_right: 3.8, foot_in_air: right}
  64.3 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 0.6, falling_ahead_deg_s: 22.3, falling_left_deg_s: 14.9, turning: -0.147, knee_left: -9.1, knee_right: 1.2, ankle_left: 27.2, ankle_right: 7.8, foot_in_air: right}
  64.4 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: 0.8, falling_ahead_deg_s: 10.6, falling_left_deg_s: 6.1, turning: -0.266, knee_left: -7.9, knee_right: -0.6, ankle_left: 26, ankle_right: 11.4, foot_in_air: right}
  64.4 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0.9, falling_ahead_deg_s: 20.7, falling_left_deg_s: 1.7, turning: -0.201, knee_left: -6.7, knee_right: 0, ankle_left: 23.3, ankle_right: 10.4, foot_in_air: right}
  64.4 s  feel() -> {lean_ahead_deg: 4, lean_left_deg: 0.8, falling_ahead_deg_s: 26.2, falling_left_deg_s: -5.2, turning: 0.076, knee_left: -5.9, knee_right: 1, ankle_left: 22.7, ankle_right: 11.3, foot_in_air: right}
  64.4 s  look() -> {me: [5.98, 0.02, -0.34], seen: 76 % of the map}
  64.4 s  feel() -> {lean_ahead_deg: 4, lean_left_deg: 0.8, falling_ahead_deg_s: 28.9, falling_left_deg_s: -6.2, turning: 0.009, knee_left: -6.2, knee_right: 1.3, ankle_left: 21.8, ankle_right: 12.1, foot_in_air: right}
  64.4 s  where() -> {x: 6, y: 0.022, heading: -0.338, seconds: 64.4}
  64.4 s  feel() -> {lean_ahead_deg: 4.8, lean_left_deg: 0.7, falling_ahead_deg_s: 40.3, falling_left_deg_s: -8, turning: -0.024, knee_left: -4, knee_right: 1.1, ankle_left: 18, ankle_right: 12.3, foot_in_air: right}
  64.4 s  feel() -> {lean_ahead_deg: 5.5, lean_left_deg: 0.6, falling_ahead_deg_s: 30.9, falling_left_deg_s: -7.9, turning: -0.068, knee_left: -4.4, knee_right: 0.1, ankle_left: 14.6, ankle_right: 13.1, foot_in_air: right}
  64.5 s  feel() -> {lean_ahead_deg: 6, lean_left_deg: 0.6, falling_ahead_deg_s: 20.1, falling_left_deg_s: 7.9, turning: -0.068, knee_left: -6, knee_right: -3.8, ankle_left: 12, ankle_right: 14, foot_in_air: right}
  64.5 s  feel() -> {lean_ahead_deg: 5.5, lean_left_deg: 0.6, falling_ahead_deg_s: -48.8, falling_left_deg_s: -6.3, turning: -0.069, knee_left: -14.5, knee_right: -4.4, ankle_left: 11.9, ankle_right: 16.4, foot_in_air: right}
  64.5 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: 0.4, falling_ahead_deg_s: -38.4, falling_left_deg_s: -9.2, turning: -0.214, knee_left: -21, knee_right: 0.5, ankle_left: 10, ankle_right: 15.3, foot_in_air: right}
  64.5 s  look() -> {me: [5.98, 0.04, -0.34], seen: 75 % of the map}
  64.5 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: 0.4, falling_ahead_deg_s: -40.4, falling_left_deg_s: -11.4, turning: -0.204, knee_left: -21.6, knee_right: -0.1, ankle_left: 10.9, ankle_right: 16.8, foot_in_air: right}
  64.5 s  where() -> {x: 5.98, y: 0.045, heading: -0.345, seconds: 64.5}
  64.5 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: 0.3, falling_ahead_deg_s: -22.5, falling_left_deg_s: -3.9, turning: -0.186, knee_left: -25, knee_right: 5.8, ankle_left: 11.7, ankle_right: 13.9, foot_in_air: right}
  64.5 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 0.2, falling_ahead_deg_s: -26.6, falling_left_deg_s: 3.3, turning: -0.237, knee_left: -29.1, knee_right: 10.4, ankle_left: 9.6, ankle_right: 10.4, foot_in_air: right}
  64.6 s  feel() -> {lean_ahead_deg: 2.8, lean_left_deg: 0.2, falling_ahead_deg_s: -51.6, falling_left_deg_s: 6.2, turning: 0.036, knee_left: -34.6, knee_right: 10, ankle_left: 10.1, ankle_right: 3.1, foot_in_air: right}
  64.6 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: 0.4, falling_ahead_deg_s: -38.4, falling_left_deg_s: 9.1, turning: 0.019, knee_left: -36.6, knee_right: 5.7, ankle_left: 11.9, ankle_right: 1.8, foot_in_air: right}
  64.6 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: 0.6, falling_ahead_deg_s: -22.6, falling_left_deg_s: 13, turning: 0.101, knee_left: -35.5, knee_right: 2.9, ankle_left: 12, ankle_right: 1.2, foot_in_air: right}
  64.6 s  look() -> {me: [5.96, 0.03, -0.36], seen: 75 % of the map}
  64.6 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: 0.6, falling_ahead_deg_s: -23.3, falling_left_deg_s: 11.9, turning: 0.123, knee_left: -34.7, knee_right: 4.6, ankle_left: 11.6, ankle_right: -0.7, foot_in_air: right}
  64.6 s  where() -> {x: 5.96, y: 0.023, heading: -0.356, seconds: 64.6}
  64.6 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0.8, falling_ahead_deg_s: -15.9, falling_left_deg_s: 9.4, turning: 0.168, knee_left: -32.1, knee_right: 1.1, ankle_left: 10.5, ankle_right: 0.6, foot_in_air: right}
  64.6 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 0.8, falling_ahead_deg_s: -16.8, falling_left_deg_s: 0.4, turning: 0.068, knee_left: -31, knee_right: 0.9, ankle_left: 8.3, ankle_right: -0.8, foot_in_air: right}
  64.7 s  feel() -> {lean_ahead_deg: 0.1, lean_left_deg: 0.8, falling_ahead_deg_s: -10.6, falling_left_deg_s: -3.9, turning: 0.099, knee_left: -30.5, knee_right: 0.8, ankle_left: 3.6, ankle_right: 0.8, foot_in_air: right}
  64.7 s  feel() -> {lean_ahead_deg: 0, lean_left_deg: 0.7, falling_ahead_deg_s: 1, falling_left_deg_s: -14.5, turning: -0.107, knee_left: -29.3, knee_right: 1.6, ankle_left: 1, ankle_right: 3.4, foot_in_air: right}
  64.7 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: 0.5, falling_ahead_deg_s: -16, falling_left_deg_s: -4.7, turning: -0.136, knee_left: -24.8, knee_right: -4.6, ankle_left: -1.9, ankle_right: 13, foot_in_air: right}
  64.7 s  look() -> {me: [5.94, 0.02, -0.35], seen: 79 % of the map}
  64.7 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: 0.5, falling_ahead_deg_s: -16.1, falling_left_deg_s: -4, turning: -0.163, knee_left: -24.7, knee_right: -6.2, ankle_left: -2.8, ankle_right: 12.8, foot_in_air: right}
  64.7 s  where() -> {x: 5.96, y: 0.025, heading: -0.346, seconds: 64.7}
  64.7 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 0.5, falling_ahead_deg_s: -16.4, falling_left_deg_s: -1.5, turning: -0.126, knee_left: -23.7, knee_right: -13.8, ankle_left: -3.6, ankle_right: 16.7, foot_in_air: none}
  64.7 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: 0.6, falling_ahead_deg_s: -7.5, falling_left_deg_s: 4.6, turning: -0.061, knee_left: -21.1, knee_right: -17.4, ankle_left: -4.6, ankle_right: 16.3, foot_in_air: none}
  64.8 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 0.7, falling_ahead_deg_s: 22.3, falling_left_deg_s: 5.6, turning: -0.1, knee_left: -19.2, knee_right: -15.9, ankle_left: -5.2, ankle_right: 19.6, foot_in_air: none}
  64.8 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 0.8, falling_ahead_deg_s: 17.2, falling_left_deg_s: 1.9, turning: -0.09, knee_left: -16.6, knee_right: -13.6, ankle_left: -4, ankle_right: 18.2, foot_in_air: none}
  64.8 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 0.6, falling_ahead_deg_s: 4.2, falling_left_deg_s: -18.7, turning: -0.059, knee_left: -15.8, knee_right: -10.2, ankle_left: -2.6, ankle_right: 18.9, foot_in_air: left}
  64.8 s  look() -> {me: [5.93, 0.01, -0.37], seen: 79 % of the map}
  64.8 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 0.6, falling_ahead_deg_s: 3.9, falling_left_deg_s: -15.7, turning: -0.078, knee_left: -15.5, knee_right: -9.9, ankle_left: -2.8, ankle_right: 18.6, foot_in_air: left}
  64.8 s  where() -> {x: 5.94, y: 0.022, heading: -0.368, seconds: 64.8}
  64.8 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: 0.2, falling_ahead_deg_s: 11.3, falling_left_deg_s: -19.9, turning: 0.076, knee_left: -15.9, knee_right: -4.3, ankle_left: -2.2, ankle_right: 19.2, foot_in_air: left}
  64.8 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: -0.2, falling_ahead_deg_s: 18.4, falling_left_deg_s: -19.5, turning: 0.103, knee_left: -14.1, knee_right: -0.2, ankle_left: -2.5, ankle_right: 17.5, foot_in_air: left}
  64.9 s  feel() -> {lean_ahead_deg: 1.1, lean_left_deg: -0.5, falling_ahead_deg_s: 37.6, falling_left_deg_s: -12.8, turning: 0.161, knee_left: -16.3, knee_right: 1.8, ankle_left: -1.8, ankle_right: 15, foot_in_air: left}
  64.9 s  feel() -> {lean_ahead_deg: 1.8, lean_left_deg: -0.7, falling_ahead_deg_s: 30.3, falling_left_deg_s: -8.7, turning: 0.089, knee_left: -15.8, knee_right: -0.3, ankle_left: -2.6, ankle_right: 13, foot_in_air: left}
  64.9 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: -0.8, falling_ahead_deg_s: 9.3, falling_left_deg_s: 1.1, turning: -0.014, knee_left: -13.9, knee_right: -6.6, ankle_left: -2.1, ankle_right: 10.6, foot_in_air: left}
  64.9 s  look() -> {me: [5.92, 0.01, -0.35], seen: 78 % of the map}
  64.9 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: -0.8, falling_ahead_deg_s: 12, falling_left_deg_s: 2.8, turning: -0.009, knee_left: -14.8, knee_right: -6.4, ankle_left: -3.2, ankle_right: 12, foot_in_air: left}
  64.9 s  where() -> {x: 5.93, y: -0.005, heading: -0.355, seconds: 64.9}
  64.9 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: -0.6, falling_ahead_deg_s: -3.3, falling_left_deg_s: 15.8, turning: 0.119, knee_left: -11.5, knee_right: -16, ankle_left: -0.1, ankle_right: 6.9, foot_in_air: left}
  64.9 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: -0.3, falling_ahead_deg_s: 0.2, falling_left_deg_s: 10.3, turning: -0.017, knee_left: -9.5, knee_right: -19.8, ankle_left: -2.2, ankle_right: 5, foot_in_air: left}
  65.0 s  feel() -> {lean_ahead_deg: 2.4, lean_left_deg: -0.2, falling_ahead_deg_s: 11.3, falling_left_deg_s: 7.8, turning: 0, knee_left: -8.4, knee_right: -20.5, ankle_left: -2.7, ankle_right: 3.8, foot_in_air: left}
  65.0 s  feel() -> {lean_ahead_deg: 2.8, lean_left_deg: -0, falling_ahead_deg_s: 20.4, falling_left_deg_s: 7.3, turning: 0.068, knee_left: -6.5, knee_right: -20.5, ankle_left: -3.2, ankle_right: 1.7, foot_in_air: left}
  65.0 s  feel() -> {lean_ahead_deg: 3.2, lean_left_deg: 0.1, falling_ahead_deg_s: 18.1, falling_left_deg_s: 3.5, turning: 0.051, knee_left: -7.2, knee_right: -21.2, ankle_left: -2.5, ankle_right: 1, foot_in_air: left}
  65.0 s  look() -> {me: [5.9, -0.01, -0.34], seen: 78 % of the map}
  65.0 s  feel() -> {lean_ahead_deg: 3.2, lean_left_deg: 0.1, falling_ahead_deg_s: 18.2, falling_left_deg_s: 3.7, turning: -0, knee_left: -6.4, knee_right: -21.1, ankle_left: -2.4, ankle_right: 0.8, foot_in_air: left}
  65.0 s  where() -> {x: 5.9, y: -0.005, heading: -0.342, seconds: 65}
  65.0 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0.2, falling_ahead_deg_s: 4.1, falling_left_deg_s: 7.7, turning: 0.2, knee_left: -6.6, knee_right: -24.8, ankle_left: -3.1, ankle_right: -0, foot_in_air: left}
  65.0 s  feel() -> {lean_ahead_deg: 3.3, lean_left_deg: 0.4, falling_ahead_deg_s: -10.5, falling_left_deg_s: 10.6, turning: 0.173, knee_left: -6.9, knee_right: -21.8, ankle_left: -2.4, ankle_right: -1.6, foot_in_air: left}
  65.1 s  feel() -> {lean_ahead_deg: 2.8, lean_left_deg: 0.6, falling_ahead_deg_s: -32.4, falling_left_deg_s: 9.3, turning: 0.188, knee_left: -5.5, knee_right: -21.7, ankle_left: -0.4, ankle_right: 1, foot_in_air: left}
  65.1 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: 0.7, falling_ahead_deg_s: -33.6, falling_left_deg_s: 2, turning: 0.018, knee_left: -4.7, knee_right: -24.6, ankle_left: 2.4, ankle_right: 0.6, foot_in_air: left}
  65.1 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 0.7, falling_ahead_deg_s: -32.1, falling_left_deg_s: 0.9, turning: 0.118, knee_left: -3, knee_right: -29, ankle_left: 5, ankle_right: -0.5, foot_in_air: left}
  65.1 s  look() -> {me: [5.9, -0.03, -0.34], seen: 78 % of the map}
  65.1 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 0.7, falling_ahead_deg_s: -29.4, falling_left_deg_s: -0.4, turning: 0.049, knee_left: -3.4, knee_right: -28.9, ankle_left: 4.9, ankle_right: -0.9, foot_in_air: left}
  65.1 s  where() -> {x: 5.87, y: -0.006, heading: -0.334, seconds: 65.1}
  65.1 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: 0.7, falling_ahead_deg_s: -20.6, falling_left_deg_s: -2.2, turning: 0.247, knee_left: 0, knee_right: -34.2, ankle_left: 5.7, ankle_right: -2.1, foot_in_air: left}
  65.1 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: 0.8, falling_ahead_deg_s: -25.2, falling_left_deg_s: 5.3, turning: 0.469, knee_left: 4.7, knee_right: -38.3, ankle_left: 7.2, ankle_right: -1.9, foot_in_air: left}
  65.2 s  feel() -> {lean_ahead_deg: 0.1, lean_left_deg: 0.8, falling_ahead_deg_s: -25.9, falling_left_deg_s: 2.8, turning: 0.281, knee_left: 7.3, knee_right: -42, ankle_left: 7.6, ankle_right: -2.8, foot_in_air: left}
  65.2 s  feel() -> {lean_ahead_deg: -0.4, lean_left_deg: 0.9, falling_ahead_deg_s: -30.2, falling_left_deg_s: -0.5, turning: 0.176, knee_left: 9.3, knee_right: -45.1, ankle_left: 9.4, ankle_right: -4, foot_in_air: left}
  65.2 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 0.9, falling_ahead_deg_s: -43.2, falling_left_deg_s: -2.7, turning: -0.08, knee_left: 10.7, knee_right: -51.4, ankle_left: 6.1, ankle_right: -9.1, foot_in_air: left}
  65.2 s  look() -> {me: [5.87, 0.0, -0.31], seen: 79 % of the map}
  65.2 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 0.9, falling_ahead_deg_s: -40.2, falling_left_deg_s: -2.4, turning: -0.083, knee_left: 11.1, knee_right: -52, ankle_left: 7.3, ankle_right: -9.5, foot_in_air: left}
  65.2 s  where() -> {x: 5.88, y: 0.005, heading: -0.307, seconds: 65.2}
  65.2 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 1, falling_ahead_deg_s: -28.9, falling_left_deg_s: 11.3, turning: -0.488, knee_left: 8.4, knee_right: -55.7, ankle_left: 1.8, ankle_right: -10.3, foot_in_air: left}
  65.2 s  feel() -> {lean_ahead_deg: -2.5, lean_left_deg: 1.4, falling_ahead_deg_s: -11.8, falling_left_deg_s: 22.3, turning: -0.878, knee_left: 2.7, knee_right: -47.6, ankle_left: 1.6, ankle_right: -11.9, foot_in_air: left}
  65.3 s  feel() -> {lean_ahead_deg: -2.7, lean_left_deg: 2.1, falling_ahead_deg_s: -3.6, falling_left_deg_s: 49.9, turning: -0.574, knee_left: -2, knee_right: -33.1, ankle_left: 4.6, ankle_right: -10.9, foot_in_air: left}
  65.3 s  feel() -> {lean_ahead_deg: -2.5, lean_left_deg: 2.9, falling_ahead_deg_s: 17.4, falling_left_deg_s: 42.4, turning: -0.316, knee_left: -23.5, knee_right: -18.5, ankle_left: 15.4, ankle_right: -6.7, foot_in_air: none}
  65.3 s  feel() -> {lean_ahead_deg: -2.2, lean_left_deg: 3.3, falling_ahead_deg_s: 17.9, falling_left_deg_s: 15.1, turning: 0.282, knee_left: -27.9, knee_right: -4.4, ankle_left: 22.9, ankle_right: -3.3, foot_in_air: none}
  65.3 s  look() -> {me: [5.9, 0.02, -0.35], seen: 78 % of the map}
  65.3 s  feel() -> {lean_ahead_deg: -2.2, lean_left_deg: 3.3, falling_ahead_deg_s: 19.1, falling_left_deg_s: 16.1, turning: 0.292, knee_left: -28.5, knee_right: -5.6, ankle_left: 23, ankle_right: -2.4, foot_in_air: none}
  65.3 s  where() -> {x: 5.91, y: 0.024, heading: -0.33, seconds: 65.3}
  65.3 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 3.5, falling_ahead_deg_s: 7.1, falling_left_deg_s: 5.6, turning: 0.747, knee_left: -23.4, knee_right: -1.2, ankle_left: 26.6, ankle_right: -2.5, foot_in_air: none}
  65.3 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: 3.6, falling_ahead_deg_s: 14, falling_left_deg_s: -11.1, turning: 0.873, knee_left: -33.7, knee_right: -1.1, ankle_left: 18.7, ankle_right: -1.5, foot_in_air: none}
  65.4 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: 3.1, falling_ahead_deg_s: -11.5, falling_left_deg_s: -42.7, turning: 0.476, knee_left: -39.3, knee_right: -1, ankle_left: 15, ankle_right: -1.3, foot_in_air: right}
  65.4 s  feel() -> {lean_ahead_deg: -1.1, lean_left_deg: 2.3, falling_ahead_deg_s: 30, falling_left_deg_s: -34.4, turning: 0.342, knee_left: -36.1, knee_right: 1.2, ankle_left: 10.8, ankle_right: -1, foot_in_air: right}
  65.4 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 1.8, falling_ahead_deg_s: 41.8, falling_left_deg_s: -17.3, turning: 0.283, knee_left: -33, knee_right: 3.6, ankle_left: 7.3, ankle_right: 0.2, foot_in_air: right}
  65.4 s  look() -> {me: [5.9, 0.02, -0.27], seen: 79 % of the map}
  65.4 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 1.8, falling_ahead_deg_s: 42, falling_left_deg_s: -16.6, turning: 0.285, knee_left: -34.4, knee_right: 3.7, ankle_left: 6.9, ankle_right: -0.8, foot_in_air: right}
```
