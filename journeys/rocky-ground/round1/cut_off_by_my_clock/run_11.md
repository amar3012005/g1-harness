# Ground 11: code error

After 65 s: 89 % of the way done, 0.7 m left. No rock, hole or loose stone was touched in the last two seconds. Most lean 8 deg. Error: my code computed too long without moving

```
   0.0 s  look() -> {me: [0.0, 0.01, 0.02], seen: 77 % of the map}
   0.0 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: 0.4, falling_ahead_deg_s: -3.9, falling_left_deg_s: -2.1, turning: -0.06, knee_left: -15.5, knee_right: -1.6, ankle_left: 1.1, ankle_right: 10.4, foot_in_air: none}
   0.0 s  NOTE eyes: I see the orange pole, too far to measure
   0.0 s  arms(left=[0.2, 0.35, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.35, 0.0, 0.3, 0.0, 0.0, 0.0])
   0.0 s  hands(0.5, 0.5)
   0.0 s  where() -> {x: 0.018, y: -0.01, heading: -0.004, seconds: 0}
   0.0 s  steps(lift=0.12, period=1.1, crouch=0)
   0.5 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: 0.7, falling_ahead_deg_s: -16.5, falling_left_deg_s: -1.6, turning: 0.037, knee_left: -14.2, knee_right: -1.1, ankle_left: 2.1, ankle_right: 10.8, foot_in_air: none}
   0.5 s  look() -> {me: [-0.0, 0.03, 0.02], seen: 77 % of the map}
   0.5 s  where() -> {x: -0.008, y: 0.008, heading: 0.014, seconds: 0.5}
   1.0 s  feel() -> {lean_ahead_deg: 2.6, lean_left_deg: 0.7, falling_ahead_deg_s: -1, falling_left_deg_s: -1.4, turning: 0.017, knee_left: -15.5, knee_right: 1.3, ankle_left: 0.9, ankle_right: 12.8, foot_in_air: none}
   1.0 s  look() -> {me: [-0.0, 0.0, 0.0], seen: 77 % of the map}
   1.0 s  where() -> {x: -0.002, y: 0.012, heading: 0.024, seconds: 1}
   1.0 s  NOTE legs: first careful steps
   1.0 s  foot_height(0, 0)
   1.0 s  walk(0.15, -0.05, 0)
   1.2 s  walk(0.15, 0, 0)
   1.3 s  walk(0.15, -0.05, -0.15)
   1.4 s  walk(0.15, 0, -0.15)
   1.5 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 1, falling_ahead_deg_s: -20.5, falling_left_deg_s: -0.5, turning: -0.067, knee_left: -10.8, knee_right: -6.4, ankle_left: 11.8, ankle_right: 13.9, foot_in_air: left}
   1.5 s  look() -> {me: [0.01, -0.01, -0.01], seen: 77 % of the map}
   1.5 s  where() -> {x: -0.001, y: 0.016, heading: -0.017, seconds: 1.5}
   1.5 s  walk(0.15, 0, 0)
   2.0 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: 0.1, falling_ahead_deg_s: -32.6, falling_left_deg_s: 3.2, turning: 0.229, knee_left: -25.6, knee_right: -7.8, ankle_left: -1.5, ankle_right: 4.5, foot_in_air: right}
   2.0 s  look() -> {me: [-0.0, -0.02, 0.02], seen: 77 % of the map}
   ... 572 lines left out ...
  56.0 s  look() -> {me: [5.77, 0.11, -0.31], seen: 77 % of the map}
  56.0 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.0 s  where() -> {x: 5.76, y: 0.116, heading: -0.298, seconds: 56}
  56.1 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.2 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.3 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.4 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.5 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: 0.5, falling_ahead_deg_s: 1.9, falling_left_deg_s: 0.9, turning: -0.393, knee_left: -17, knee_right: -24.4, ankle_left: 14.4, ankle_right: -6.3, foot_in_air: left}
  56.5 s  look() -> {me: [5.79, 0.12, -0.47], seen: 75 % of the map}
  56.5 s  arms(left=[0.2, 0.52, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.52, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.5 s  where() -> {x: 5.77, y: 0.12, heading: -0.475, seconds: 56.5}
  56.6 s  arms(left=[0.2, 0.49, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.49, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.7 s  arms(left=[0.2, 0.46, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.46, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.8 s  arms(left=[0.2, 0.43, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.43, 0.0, 0.3, 0.0, 0.0, 0.0])
  56.9 s  NOTE Arms out: catching my balance
  56.9 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  57.0 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.3, falling_ahead_deg_s: -20.6, falling_left_deg_s: 7.1, turning: -0.125, knee_left: -25.1, knee_right: -6.1, ankle_left: -0.9, ankle_right: 12.1, foot_in_air: right}
  57.0 s  look() -> {me: [5.78, 0.16, -0.59], seen: 75 % of the map}
  57.0 s  where() -> {x: 5.78, y: 0.152, heading: -0.597, seconds: 57}
  57.5 s  feel() -> {lean_ahead_deg: 1.8, lean_left_deg: 0.1, falling_ahead_deg_s: -34, falling_left_deg_s: 4.7, turning: -0.511, knee_left: -4.6, knee_right: -30.9, ankle_left: 0.5, ankle_right: -6.6, foot_in_air: left}
  57.5 s  look() -> {me: [5.78, 0.14, -0.78], seen: 73 % of the map}
  57.5 s  where() -> {x: 5.8, y: 0.155, heading: -0.782, seconds: 57.5}
  57.5 s  walk(0, 0, -0.267)
  57.6 s  walk(0, 0, -0.221)
  57.7 s  walk(0, 0, -0.202)
  57.8 s  walk(0, 0, -0.157)
  58.0 s  feel() -> {lean_ahead_deg: 3.2, lean_left_deg: 0.7, falling_ahead_deg_s: -34.5, falling_left_deg_s: -4.7, turning: -0.494, knee_left: -24.8, knee_right: 5.7, ankle_left: 16.7, ankle_right: 13.5, foot_in_air: right}
  58.0 s  look() -> {me: [5.79, 0.19, -0.89], seen: 69 % of the map}
  58.0 s  where() -> {x: 5.79, y: 0.195, heading: -0.899, seconds: 58}
  58.0 s  walk(0, 0, 0.3)
  58.4 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  58.5 s  feel() -> {lean_ahead_deg: 3.2, lean_left_deg: -0.6, falling_ahead_deg_s: -18.8, falling_left_deg_s: 6.6, turning: 0.043, knee_left: -11, knee_right: -17.4, ankle_left: -3.3, ankle_right: -2.3, foot_in_air: left}
  58.5 s  look() -> {me: [5.73, 0.2, -0.96], seen: 71 % of the map}
  58.5 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  58.5 s  where() -> {x: 5.7, y: 0.2, heading: -0.959, seconds: 58.5}
  58.6 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  58.7 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  58.8 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  58.9 s  NOTE Arms out: catching my balance
  58.9 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  59.0 s  feel() -> {lean_ahead_deg: 4.9, lean_left_deg: 0.9, falling_ahead_deg_s: -1.2, falling_left_deg_s: 1.1, turning: 0.19, knee_left: -19.2, knee_right: -1.5, ankle_left: -1.3, ankle_right: 3.9, foot_in_air: right}
  59.0 s  look() -> {me: [5.78, 0.2, -0.83], seen: 72 % of the map}
  59.0 s  where() -> {x: 5.79, y: 0.226, heading: -0.842, seconds: 59}
  59.5 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: 0.8, falling_ahead_deg_s: 29.3, falling_left_deg_s: -6.1, turning: 0.311, knee_left: -4.6, knee_right: -1, ankle_left: 17.7, ankle_right: 14.9, foot_in_air: left}
  59.5 s  look() -> {me: [5.78, 0.16, -0.72], seen: 72 % of the map}
  59.5 s  where() -> {x: 5.77, y: 0.157, heading: -0.693, seconds: 59.5}
  59.9 s  walk(0, 0, 0.29)
  60.0 s  feel() -> {lean_ahead_deg: 1.8, lean_left_deg: -0.1, falling_ahead_deg_s: 37.7, falling_left_deg_s: -0.5, turning: 0.423, knee_left: -18.8, knee_right: -19.9, ankle_left: -7.6, ankle_right: -4.7, foot_in_air: right}
  60.0 s  look() -> {me: [5.72, 0.15, -0.55], seen: 76 % of the map}
  60.0 s  where() -> {x: 5.71, y: 0.168, heading: -0.562, seconds: 60}
  60.0 s  walk(0, 0, 0.228)
  60.1 s  walk(0, 0, 0.2)
  60.2 s  walk(0, 0, 0.18)
  60.3 s  walk(0, 0, 0.165)
  60.4 s  stand()
  60.7 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: 0.3, falling_ahead_deg_s: -42.1, falling_left_deg_s: -18.8, turning: 0.071, knee_left: 11.2, knee_right: -17.3, ankle_left: 20.4, ankle_right: 21.8, foot_in_air: left}
  60.8 s  look() -> {me: [5.7, 0.1, -0.41], seen: 76 % of the map}
  60.8 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  60.8 s  where() -> {x: 5.72, y: 0.122, heading: -0.396, seconds: 60.8}
  60.8 s  walk(0.15, 0, 0.15)
  60.9 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.0 s  arms(left=[0.2, 0.52, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.52, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.1 s  arms(left=[0.2, 0.49, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.49, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.2 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 1.3, falling_ahead_deg_s: -10.1, falling_left_deg_s: 0.1, turning: 0.18, knee_left: -28.7, knee_right: 9.1, ankle_left: -0.8, ankle_right: 7.3, foot_in_air: right}
  61.2 s  arms(left=[0.2, 0.46, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.46, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.3 s  look() -> {me: [5.68, 0.2, -0.34], seen: 74 % of the map}
  61.3 s  arms(left=[0.2, 0.43, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.43, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.3 s  where() -> {x: 5.69, y: 0.205, heading: -0.32, seconds: 61.3}
  61.4 s  arms(left=[0.2, 0.4, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.4, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.5 s  arms(left=[0.2, 0.37, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.37, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.5 s  walk(0.15, 0, 0)
  61.6 s  arms(left=[0.2, 0.34, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.34, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.7 s  feel() -> {lean_ahead_deg: 4.4, lean_left_deg: 1.4, falling_ahead_deg_s: 23.5, falling_left_deg_s: -6.8, turning: 0.075, knee_left: -13.7, knee_right: 1.9, ankle_left: 8.4, ankle_right: 11.7, foot_in_air: left}
  61.7 s  arms(left=[0.2, 0.31, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.31, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.8 s  look() -> {me: [5.68, 0.16, -0.28], seen: 73 % of the map}
  61.8 s  arms(left=[0.2, 0.28, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.28, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.8 s  where() -> {x: 5.7, y: 0.172, heading: -0.287, seconds: 61.8}
  61.9 s  arms(left=[0.2, 0.25, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.25, 0.0, 0.3, 0.0, 0.0, 0.0])
  61.9 s  walk(0.15, 0.05, 0.15)
  62.0 s  arms(left=[0.2, 0.22, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.22, 0.0, 0.3, 0.0, 0.0, 0.0])
  62.0 s  walk(0.15, 0, 0.15)
  62.1 s  arms(left=[0.2, 0.2, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.2, 0.0, 0.3, 0.0, 0.0, 0.0])
  62.2 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: -0.5, falling_ahead_deg_s: 39.8, falling_left_deg_s: 11.4, turning: 0.229, knee_left: 3.8, knee_right: -22.5, ankle_left: 8.9, ankle_right: 3.1, foot_in_air: right}
  62.2 s  walk(0.15, 0, 0)
  62.3 s  look() -> {me: [5.67, 0.17, -0.23], seen: 73 % of the map}
  62.3 s  where() -> {x: 5.68, y: 0.157, heading: -0.219, seconds: 62.3}
  62.4 s  walk(0.15, 0.05, 0)
  62.6 s  walk(0.15, 0, 0)
  62.7 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: 1, falling_ahead_deg_s: 49.8, falling_left_deg_s: -13, turning: -0.249, knee_left: -5.9, knee_right: -1.6, ankle_left: 14.8, ankle_right: 3.1, foot_in_air: left}
  62.8 s  look() -> {me: [5.69, 0.12, -0.2], seen: 73 % of the map}
  62.8 s  where() -> {x: 5.7, y: 0.132, heading: -0.214, seconds: 62.8}
  63.0 s  walk(0.15, 0, 0.15)
  63.1 s  walk(0.15, 0, 0)
  63.2 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: -0.6, falling_ahead_deg_s: -14.1, falling_left_deg_s: 26.4, turning: -0.061, knee_left: 6.5, knee_right: -21, ankle_left: 0.3, ankle_right: 8.9, foot_in_air: right}
  63.2 s  feel() -> {lean_ahead_deg: 0.2, lean_left_deg: -0, falling_ahead_deg_s: 4.7, falling_left_deg_s: 32.4, turning: -0.193, knee_left: 7.3, knee_right: -19.5, ankle_left: 0.6, ankle_right: 8.3, foot_in_air: right}
  63.2 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: 0.4, falling_ahead_deg_s: 29.7, falling_left_deg_s: 7, turning: -0.084, knee_left: 1.1, knee_right: -21, ankle_left: 13.5, ankle_right: 8.1, foot_in_air: right}
  63.2 s  look() -> {me: [5.76, 0.16, -0.23], seen: 77 % of the map}
  63.2 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: 0.4, falling_ahead_deg_s: 29.4, falling_left_deg_s: 6.3, turning: -0.085, knee_left: 0.7, knee_right: -21.1, ankle_left: 12.8, ankle_right: 7.4, foot_in_air: right}
  63.2 s  where() -> {x: 5.76, y: 0.149, heading: -0.226, seconds: 63.2}
  63.2 s  feel() -> {lean_ahead_deg: 1.4, lean_left_deg: 0.4, falling_ahead_deg_s: 31.8, falling_left_deg_s: -1.6, turning: 0.113, knee_left: 1.6, knee_right: -19.2, ankle_left: 16.8, ankle_right: 6.8, foot_in_air: right}
  63.2 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: 0.2, falling_ahead_deg_s: 36.8, falling_left_deg_s: -16, turning: -0.033, knee_left: -12.7, knee_right: -11.6, ankle_left: 10.1, ankle_right: 6.5, foot_in_air: right}
  63.3 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.1, falling_ahead_deg_s: 31.3, falling_left_deg_s: -16.8, turning: -0.284, knee_left: -24, knee_right: -2.1, ankle_left: 4.6, ankle_right: 5.7, foot_in_air: right}
  63.3 s  feel() -> {lean_ahead_deg: 3.6, lean_left_deg: -0.2, falling_ahead_deg_s: 32.9, falling_left_deg_s: 3.9, turning: -0.159, knee_left: -23.6, knee_right: -0.5, ankle_left: 1.2, ankle_right: 6.6, foot_in_air: right}
  63.3 s  feel() -> {lean_ahead_deg: 4.2, lean_left_deg: 0, falling_ahead_deg_s: 18, falling_left_deg_s: 16.5, turning: 0.075, knee_left: -21.8, knee_right: 0.1, ankle_left: -1.2, ankle_right: 8.8, foot_in_air: right}
  63.3 s  look() -> {me: [5.78, 0.2, -0.24], seen: 78 % of the map}
  63.3 s  feel() -> {lean_ahead_deg: 4.2, lean_left_deg: 0, falling_ahead_deg_s: 20.5, falling_left_deg_s: 16.1, turning: 0.074, knee_left: -21.5, knee_right: 1.1, ankle_left: -1.3, ankle_right: 8.5, foot_in_air: right}
  63.3 s  where() -> {x: 5.79, y: 0.192, heading: -0.234, seconds: 63.3}
  63.3 s  feel() -> {lean_ahead_deg: 4.6, lean_left_deg: 0.4, falling_ahead_deg_s: 19.3, falling_left_deg_s: 25.8, turning: 0.263, knee_left: -24, knee_right: -0.5, ankle_left: -3.6, ankle_right: 8.5, foot_in_air: right}
  63.3 s  feel() -> {lean_ahead_deg: 5.1, lean_left_deg: 0.8, falling_ahead_deg_s: 25.2, falling_left_deg_s: 13.3, turning: 0.195, knee_left: -23.1, knee_right: -1.2, ankle_left: -6, ankle_right: 6, foot_in_air: right}
  63.4 s  feel() -> {lean_ahead_deg: 5.6, lean_left_deg: 1.1, falling_ahead_deg_s: 18.5, falling_left_deg_s: 14.2, turning: 0.087, knee_left: -21.6, knee_right: 0.9, ankle_left: -5, ankle_right: 6.5, foot_in_air: right}
  63.4 s  feel() -> {lean_ahead_deg: 5.7, lean_left_deg: 1.1, falling_ahead_deg_s: -2.9, falling_left_deg_s: -0.4, turning: -0.063, knee_left: -24, knee_right: -0.7, ankle_left: -4.8, ankle_right: 4.7, foot_in_air: right}
  63.4 s  feel() -> {lean_ahead_deg: 5.5, lean_left_deg: 1.1, falling_ahead_deg_s: -20.7, falling_left_deg_s: -4.6, turning: -0.015, knee_left: -24.7, knee_right: -1, ankle_left: -5.2, ankle_right: 3.4, foot_in_air: right}
  63.4 s  look() -> {me: [5.79, 0.21, -0.24], seen: 74 % of the map}
  63.4 s  feel() -> {lean_ahead_deg: 5.5, lean_left_deg: 1.1, falling_ahead_deg_s: -19.6, falling_left_deg_s: -2.7, turning: -0.028, knee_left: -24, knee_right: -1.9, ankle_left: -4.7, ankle_right: 3.9, foot_in_air: right}
  63.4 s  where() -> {x: 5.79, y: 0.198, heading: -0.219, seconds: 63.4}
  63.4 s  feel() -> {lean_ahead_deg: 5.1, lean_left_deg: 1, falling_ahead_deg_s: -20.9, falling_left_deg_s: 2.1, turning: 0.125, knee_left: -24.6, knee_right: -1.6, ankle_left: -4.1, ankle_right: 0.5, foot_in_air: right}
  63.4 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: 1.2, falling_ahead_deg_s: -20.8, falling_left_deg_s: 7.7, turning: 0.124, knee_left: -24.3, knee_right: -1.4, ankle_left: -2.8, ankle_right: -0.4, foot_in_air: right}
  63.5 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: 1.3, falling_ahead_deg_s: -33.1, falling_left_deg_s: 8.3, turning: 0.16, knee_left: -28.4, knee_right: -1.4, ankle_left: -1.4, ankle_right: 0.2, foot_in_air: right}
  63.5 s  feel() -> {lean_ahead_deg: 3.5, lean_left_deg: 1.5, falling_ahead_deg_s: -24.6, falling_left_deg_s: 6, turning: 0.039, knee_left: -29.4, knee_right: -0.6, ankle_left: -0.2, ankle_right: -0.2, foot_in_air: right}
  63.5 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: 1.5, falling_ahead_deg_s: -22.4, falling_left_deg_s: 0.6, turning: 0.056, knee_left: -30, knee_right: 0.3, ankle_left: 1.8, ankle_right: -0.7, foot_in_air: right}
  63.5 s  look() -> {me: [5.79, 0.22, -0.2], seen: 76 % of the map}
  63.5 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: 1.5, falling_ahead_deg_s: -24.7, falling_left_deg_s: 0.4, turning: 0.083, knee_left: -30.1, knee_right: 0.7, ankle_left: 2, ankle_right: -0.6, foot_in_air: right}
  63.5 s  where() -> {x: 5.79, y: 0.225, heading: -0.216, seconds: 63.5}
  63.5 s  feel() -> {lean_ahead_deg: 2.5, lean_left_deg: 1.5, falling_ahead_deg_s: -29.2, falling_left_deg_s: -2.4, turning: 0.216, knee_left: -32.4, knee_right: 1.5, ankle_left: 2.9, ankle_right: -0.7, foot_in_air: right}
  63.5 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: 1.4, falling_ahead_deg_s: -32.5, falling_left_deg_s: -3.3, turning: 0.268, knee_left: -31.9, knee_right: 1.2, ankle_left: 2.2, ankle_right: -0.6, foot_in_air: right}
  63.6 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: 1.3, falling_ahead_deg_s: -20.4, falling_left_deg_s: -4.3, turning: 0.3, knee_left: -31.9, knee_right: 2.3, ankle_left: 4.8, ankle_right: -0.3, foot_in_air: right}
  63.6 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 1.2, falling_ahead_deg_s: -19.7, falling_left_deg_s: -8.4, turning: 0.21, knee_left: -29.9, knee_right: 2.6, ankle_left: 4.9, ankle_right: -0.3, foot_in_air: right}
  63.6 s  feel() -> {lean_ahead_deg: 0.4, lean_left_deg: 0.9, falling_ahead_deg_s: -25, falling_left_deg_s: -16.6, turning: 0.19, knee_left: -30.1, knee_right: 2.3, ankle_left: 4.5, ankle_right: 0.4, foot_in_air: right}
  63.6 s  look() -> {me: [5.79, 0.21, -0.2], seen: 77 % of the map}
  63.6 s  feel() -> {lean_ahead_deg: 0.4, lean_left_deg: 0.9, falling_ahead_deg_s: -24.2, falling_left_deg_s: -16.5, turning: 0.181, knee_left: -30.6, knee_right: 3.9, ankle_left: 4.5, ankle_right: -0.9, foot_in_air: right}
  63.6 s  where() -> {x: 5.79, y: 0.201, heading: -0.19, seconds: 63.6}
  63.6 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: 0.7, falling_ahead_deg_s: -17.6, falling_left_deg_s: -18.5, turning: 0.012, knee_left: -31, knee_right: 4.6, ankle_left: 2, ankle_right: -0.5, foot_in_air: none}
  63.6 s  feel() -> {lean_ahead_deg: -0.4, lean_left_deg: 0.4, falling_ahead_deg_s: -12.8, falling_left_deg_s: -12.5, turning: -0.023, knee_left: -32, knee_right: 5.2, ankle_left: -1.1, ankle_right: -0.3, foot_in_air: none}
  63.7 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 0.3, falling_ahead_deg_s: -1.1, falling_left_deg_s: 0.4, turning: 0.178, knee_left: -31.5, knee_right: -6.8, ankle_left: 0.7, ankle_right: 6.3, foot_in_air: none}
  63.7 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: 0.5, falling_ahead_deg_s: -3.2, falling_left_deg_s: 10.1, turning: 0.301, knee_left: -28.4, knee_right: -9.8, ankle_left: -1.9, ankle_right: 13.9, foot_in_air: none}
  63.7 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: 0.5, falling_ahead_deg_s: 12, falling_left_deg_s: -0.4, turning: -0.015, knee_left: -20.1, knee_right: -6, ankle_left: -1.4, ankle_right: 21.5, foot_in_air: left}
  63.7 s  look() -> {me: [5.82, 0.18, -0.18], seen: 77 % of the map}
  63.7 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: 0.5, falling_ahead_deg_s: 9, falling_left_deg_s: -0.6, turning: -0.004, knee_left: -18.5, knee_right: -6.4, ankle_left: -0.3, ankle_right: 21.2, foot_in_air: left}
  63.7 s  where() -> {x: 5.83, y: 0.177, heading: -0.187, seconds: 63.7}
  63.7 s  feel() -> {lean_ahead_deg: -0.5, lean_left_deg: 0.4, falling_ahead_deg_s: 10.8, falling_left_deg_s: -4.7, turning: -0.191, knee_left: -15.8, knee_right: -2.4, ankle_left: 0.8, ankle_right: 23.2, foot_in_air: left}
  63.7 s  feel() -> {lean_ahead_deg: -0, lean_left_deg: 0.3, falling_ahead_deg_s: 29.9, falling_left_deg_s: -8.2, turning: -0.295, knee_left: -14.5, knee_right: -1.9, ankle_left: 0.2, ankle_right: 22.8, foot_in_air: left}
  63.8 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0.2, falling_ahead_deg_s: 47.9, falling_left_deg_s: -8.7, turning: -0.184, knee_left: -13.9, knee_right: -2.2, ankle_left: -1, ankle_right: 21.1, foot_in_air: left}
  63.8 s  feel() -> {lean_ahead_deg: 1.8, lean_left_deg: -0.2, falling_ahead_deg_s: 51.4, falling_left_deg_s: -22.5, turning: -0.223, knee_left: -12.4, knee_right: -1.3, ankle_left: -2.1, ankle_right: 18.5, foot_in_air: left}
  63.8 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: -0.4, falling_ahead_deg_s: 27.6, falling_left_deg_s: 0.3, turning: -0.31, knee_left: -12, knee_right: -7.2, ankle_left: -0.4, ankle_right: 14.4, foot_in_air: left}
  63.8 s  look() -> {me: [5.84, 0.14, -0.22], seen: 78 % of the map}
  63.8 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: -0.4, falling_ahead_deg_s: 29.7, falling_left_deg_s: -0.7, turning: -0.31, knee_left: -12.4, knee_right: -6.9, ankle_left: -0, ankle_right: 14.2, foot_in_air: left}
  63.8 s  where() -> {x: 5.84, y: 0.153, heading: -0.202, seconds: 63.8}
  63.8 s  feel() -> {lean_ahead_deg: 3.3, lean_left_deg: -0.3, falling_ahead_deg_s: 27.8, falling_left_deg_s: 11.4, turning: -0.021, knee_left: -11.9, knee_right: -9.9, ankle_left: 2.4, ankle_right: 11.8, foot_in_air: left}
  63.8 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: -0.1, falling_ahead_deg_s: 32.6, falling_left_deg_s: 8.5, turning: 0.016, knee_left: -9.6, knee_right: -10.9, ankle_left: 1.2, ankle_right: 11.3, foot_in_air: left}
  63.9 s  feel() -> {lean_ahead_deg: 4.5, lean_left_deg: -0, falling_ahead_deg_s: 27.1, falling_left_deg_s: 0.1, turning: -0.028, knee_left: -8.8, knee_right: -10.4, ankle_left: 1.6, ankle_right: 10.3, foot_in_air: left}
  63.9 s  feel() -> {lean_ahead_deg: 5.1, lean_left_deg: 0, falling_ahead_deg_s: 26.1, falling_left_deg_s: -0.2, turning: 0.014, knee_left: -7.9, knee_right: -9.3, ankle_left: 2.7, ankle_right: 10.2, foot_in_air: left}
  63.9 s  feel() -> {lean_ahead_deg: 5.8, lean_left_deg: 0, falling_ahead_deg_s: 33.6, falling_left_deg_s: 0.9, turning: -0.064, knee_left: -7.6, knee_right: -6.5, ankle_left: 3.3, ankle_right: 7.3, foot_in_air: left}
  63.9 s  look() -> {me: [5.84, 0.15, -0.2], seen: 76 % of the map}
  63.9 s  feel() -> {lean_ahead_deg: 5.8, lean_left_deg: 0, falling_ahead_deg_s: 33.9, falling_left_deg_s: 1.7, turning: -0.051, knee_left: -9, knee_right: -7.1, ankle_left: 3.2, ankle_right: 8.7, foot_in_air: left}
  63.9 s  where() -> {x: 5.85, y: 0.135, heading: -0.211, seconds: 63.9}
  63.9 s  feel() -> {lean_ahead_deg: 6.1, lean_left_deg: -0, falling_ahead_deg_s: 7.3, falling_left_deg_s: -4, turning: -0.107, knee_left: -5, knee_right: -6.4, ankle_left: 6.4, ankle_right: 7.7, foot_in_air: left}
  63.9 s  feel() -> {lean_ahead_deg: 5.9, lean_left_deg: -0, falling_ahead_deg_s: -21.2, falling_left_deg_s: -2, turning: 0.293, knee_left: -2.1, knee_right: -11, ankle_left: 11, ankle_right: 4.8, foot_in_air: left}
  64.0 s  feel() -> {lean_ahead_deg: 5.3, lean_left_deg: -0.1, falling_ahead_deg_s: -35.5, falling_left_deg_s: -7.3, turning: 0.204, knee_left: 0.3, knee_right: -15.6, ankle_left: 16.8, ankle_right: 4.1, foot_in_air: left}
  64.0 s  feel() -> {lean_ahead_deg: 4.6, lean_left_deg: -0.3, falling_ahead_deg_s: -41.4, falling_left_deg_s: -8.3, turning: 0.009, knee_left: 1.1, knee_right: -19.8, ankle_left: 16.4, ankle_right: 3.8, foot_in_air: left}
  64.0 s  feel() -> {lean_ahead_deg: 4, lean_left_deg: -0.4, falling_ahead_deg_s: -31.7, falling_left_deg_s: -4.8, turning: -0.155, knee_left: -2, knee_right: -20.4, ankle_left: 12.4, ankle_right: 3.9, foot_in_air: left}
  64.0 s  look() -> {me: [5.86, 0.13, -0.19], seen: 74 % of the map}
  64.0 s  feel() -> {lean_ahead_deg: 4, lean_left_deg: -0.4, falling_ahead_deg_s: -29.9, falling_left_deg_s: -5.4, turning: -0.179, knee_left: -1.1, knee_right: -19.9, ankle_left: 12.6, ankle_right: 4.6, foot_in_air: left}
  64.0 s  where() -> {x: 5.87, y: 0.152, heading: -0.188, seconds: 64}
  64.0 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: -0.4, falling_ahead_deg_s: -43.5, falling_left_deg_s: -0.8, turning: -0.105, knee_left: -6, knee_right: -18.4, ankle_left: 15.7, ankle_right: 5.9, foot_in_air: left}
  64.0 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: -0.4, falling_ahead_deg_s: -40.3, falling_left_deg_s: -1.7, turning: -0.116, knee_left: -11.2, knee_right: -15.2, ankle_left: 14.2, ankle_right: 6.8, foot_in_air: left}
  64.1 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: -0.6, falling_ahead_deg_s: -35.5, falling_left_deg_s: -9.6, turning: -0.31, knee_left: -15.5, knee_right: -14.2, ankle_left: 13.7, ankle_right: 5.1, foot_in_air: left}
  64.1 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: -0.8, falling_ahead_deg_s: -45.3, falling_left_deg_s: -9.2, turning: -0.192, knee_left: -19.6, knee_right: -16.4, ankle_left: 11.1, ankle_right: 2.2, foot_in_air: left}
  64.1 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: -1.1, falling_ahead_deg_s: -33.1, falling_left_deg_s: -16.6, turning: -0.099, knee_left: -20.8, knee_right: -18, ankle_left: 8.6, ankle_right: -0.8, foot_in_air: left}
  64.1 s  look() -> {me: [5.86, 0.15, -0.22], seen: 77 % of the map}
  64.1 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: -1.1, falling_ahead_deg_s: -30.6, falling_left_deg_s: -15.2, turning: -0.029, knee_left: -19.5, knee_right: -17.9, ankle_left: 10, ankle_right: -1.8, foot_in_air: left}
  64.1 s  where() -> {x: 5.85, y: 0.144, heading: -0.21, seconds: 64.1}
  64.1 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: -1.3, falling_ahead_deg_s: -18.2, falling_left_deg_s: -5.9, turning: 0.049, knee_left: -18.6, knee_right: -19.7, ankle_left: 6.4, ankle_right: -2.4, foot_in_air: left}
  64.1 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: -1.4, falling_ahead_deg_s: -1.4, falling_left_deg_s: 1.3, turning: 0.272, knee_left: -13.2, knee_right: -22.7, ankle_left: 1.6, ankle_right: -3, foot_in_air: left}
  64.2 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: -1.3, falling_ahead_deg_s: 0.9, falling_left_deg_s: 11.2, turning: 0.366, knee_left: -2.2, knee_right: -25.7, ankle_left: 0.4, ankle_right: -4.3, foot_in_air: left}
  64.2 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: -1.1, falling_ahead_deg_s: -0.8, falling_left_deg_s: 12.9, turning: 0.263, knee_left: 0.8, knee_right: -28.8, ankle_left: 1.1, ankle_right: -3.3, foot_in_air: none}
  64.2 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: -0.9, falling_ahead_deg_s: 5.8, falling_left_deg_s: 10.5, turning: 0.124, knee_left: 2.2, knee_right: -32.6, ankle_left: -0.5, ankle_right: -4.3, foot_in_air: none}
  64.2 s  look() -> {me: [5.88, 0.15, -0.2], seen: 77 % of the map}
  64.2 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: -0.9, falling_ahead_deg_s: 7.3, falling_left_deg_s: 10.5, turning: 0.205, knee_left: 1.7, knee_right: -32.9, ankle_left: 0.5, ankle_right: -4.1, foot_in_air: none}
  64.2 s  where() -> {x: 5.89, y: 0.14, heading: -0.201, seconds: 64.2}
  64.2 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: -0.8, falling_ahead_deg_s: 17.8, falling_left_deg_s: 4.2, turning: -0.017, knee_left: 1.9, knee_right: -31.7, ankle_left: 0.6, ankle_right: -3, foot_in_air: none}
  64.2 s  feel() -> {lean_ahead_deg: -0.4, lean_left_deg: -0.7, falling_ahead_deg_s: 12.4, falling_left_deg_s: 16.3, turning: -0.112, knee_left: 4.9, knee_right: -29.2, ankle_left: 0.8, ankle_right: -1.4, foot_in_air: none}
  64.3 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: -0.3, falling_ahead_deg_s: 15.3, falling_left_deg_s: 28.5, turning: -0.07, knee_left: 6.8, knee_right: -25, ankle_left: 0.5, ankle_right: 2.2, foot_in_air: right}
  64.3 s  feel() -> {lean_ahead_deg: -0, lean_left_deg: 0.3, falling_ahead_deg_s: 4.5, falling_left_deg_s: 21.3, turning: -0.045, knee_left: -1, knee_right: -21, ankle_left: 11.7, ankle_right: 4.6, foot_in_air: right}
  64.3 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 0.5, falling_ahead_deg_s: 37.7, falling_left_deg_s: 0.6, turning: -0.022, knee_left: -0.1, knee_right: -18.5, ankle_left: 18.9, ankle_right: 4.7, foot_in_air: right}
  64.3 s  look() -> {me: [5.89, 0.16, -0.2], seen: 76 % of the map}
  64.3 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 0.5, falling_ahead_deg_s: 37.6, falling_left_deg_s: -0.6, turning: -0.027, knee_left: -0.9, knee_right: -18, ankle_left: 18.8, ankle_right: 3.6, foot_in_air: right}
  64.3 s  where() -> {x: 5.91, y: 0.166, heading: -0.201, seconds: 64.3}
  64.3 s  feel() -> {lean_ahead_deg: 1.4, lean_left_deg: 0.6, falling_ahead_deg_s: 34.5, falling_left_deg_s: -6.5, turning: 0.127, knee_left: -6.7, knee_right: -12.9, ankle_left: 16.5, ankle_right: 5.3, foot_in_air: right}
  64.3 s  feel() -> {lean_ahead_deg: 2, lean_left_deg: 0.3, falling_ahead_deg_s: 30.5, falling_left_deg_s: -17.8, turning: -0.17, knee_left: -20.2, knee_right: -5.2, ankle_left: 8.4, ankle_right: 4.5, foot_in_air: right}
  64.4 s  feel() -> {lean_ahead_deg: 2.5, lean_left_deg: -0, falling_ahead_deg_s: 19.6, falling_left_deg_s: -9.7, turning: -0.232, knee_left: -28, knee_right: 0.4, ankle_left: 1.8, ankle_right: 3.3, foot_in_air: right}
  64.4 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: -0.1, falling_ahead_deg_s: 21.7, falling_left_deg_s: 3.9, turning: -0.115, knee_left: -29.6, knee_right: 1.6, ankle_left: -2.8, ankle_right: 2.5, foot_in_air: right}
  64.4 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0.1, falling_ahead_deg_s: 14.5, falling_left_deg_s: 9.5, turning: -0.013, knee_left: -29.3, knee_right: 2.2, ankle_left: -5.8, ankle_right: 3.1, foot_in_air: right}
  64.4 s  look() -> {me: [5.91, 0.21, -0.21], seen: 77 % of the map}
  64.4 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0.1, falling_ahead_deg_s: 14.3, falling_left_deg_s: 10.5, turning: 0.003, knee_left: -28.8, knee_right: 2.5, ankle_left: -4.8, ankle_right: 3.7, foot_in_air: right}
  64.4 s  where() -> {x: 5.91, y: 0.183, heading: -0.208, seconds: 64.4}
  64.4 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: 0.3, falling_ahead_deg_s: 27.3, falling_left_deg_s: 16.3, turning: 0.159, knee_left: -28.8, knee_right: 3.2, ankle_left: -6.2, ankle_right: 5, foot_in_air: right}
  64.4 s  feel() -> {lean_ahead_deg: 4.5, lean_left_deg: 0.5, falling_ahead_deg_s: 26.6, falling_left_deg_s: 10.6, turning: 0.165, knee_left: -27.8, knee_right: 2.2, ankle_left: -7.6, ankle_right: 5.8, foot_in_air: right}
  64.5 s  feel() -> {lean_ahead_deg: 5, lean_left_deg: 0.7, falling_ahead_deg_s: 19.8, falling_left_deg_s: 11.8, turning: 0.184, knee_left: -25.8, knee_right: 2.9, ankle_left: -8, ankle_right: 5.9, foot_in_air: right}
  64.5 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: 0.9, falling_ahead_deg_s: 10.6, falling_left_deg_s: 5.4, turning: -0.091, knee_left: -24.3, knee_right: 0.3, ankle_left: -7.7, ankle_right: 5.2, foot_in_air: right}
  64.5 s  feel() -> {lean_ahead_deg: 5.2, lean_left_deg: 0.8, falling_ahead_deg_s: -19, falling_left_deg_s: -9.1, turning: 0.022, knee_left: -26.1, knee_right: -0.8, ankle_left: -6.5, ankle_right: 4.9, foot_in_air: right}
  64.5 s  look() -> {me: [5.93, 0.18, -0.21], seen: 75 % of the map}
  64.5 s  feel() -> {lean_ahead_deg: 5.2, lean_left_deg: 0.8, falling_ahead_deg_s: -16.9, falling_left_deg_s: -8, turning: 0.01, knee_left: -25.9, knee_right: 0.1, ankle_left: -6.9, ankle_right: 5.4, foot_in_air: right}
  64.5 s  where() -> {x: 5.93, y: 0.197, heading: -0.216, seconds: 64.5}
  64.5 s  feel() -> {lean_ahead_deg: 4.8, lean_left_deg: 0.7, falling_ahead_deg_s: -23.1, falling_left_deg_s: -3.2, turning: 0.133, knee_left: -26.7, knee_right: -0.5, ankle_left: -6.6, ankle_right: 4.5, foot_in_air: right}
  64.5 s  feel() -> {lean_ahead_deg: 4.3, lean_left_deg: 0.7, falling_ahead_deg_s: -25.4, falling_left_deg_s: 6, turning: 0.23, knee_left: -27.2, knee_right: -1.7, ankle_left: -4.3, ankle_right: 2.7, foot_in_air: right}
  64.6 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 0.8, falling_ahead_deg_s: -27.3, falling_left_deg_s: 10.3, turning: 0.137, knee_left: -27.4, knee_right: -3.5, ankle_left: -4, ankle_right: 1.6, foot_in_air: right}
  64.6 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: 1, falling_ahead_deg_s: -29.2, falling_left_deg_s: 11.1, turning: 0.221, knee_left: -28, knee_right: -7.1, ankle_left: -1.9, ankle_right: 2.1, foot_in_air: right}
  64.6 s  feel() -> {lean_ahead_deg: 2.5, lean_left_deg: 1.2, falling_ahead_deg_s: -28.9, falling_left_deg_s: 6.3, turning: 0.279, knee_left: -24.7, knee_right: -10.3, ankle_left: -1, ankle_right: 4.6, foot_in_air: right}
  64.6 s  look() -> {me: [5.94, 0.18, -0.19], seen: 77 % of the map}
  64.6 s  feel() -> {lean_ahead_deg: 2.5, lean_left_deg: 1.2, falling_ahead_deg_s: -28, falling_left_deg_s: 7.6, turning: 0.295, knee_left: -25.9, knee_right: -10.4, ankle_left: -0.3, ankle_right: 3.7, foot_in_air: right}
  64.6 s  where() -> {x: 5.91, y: 0.185, heading: -0.191, seconds: 64.6}
  64.6 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: 1.2, falling_ahead_deg_s: -34.1, falling_left_deg_s: -3.4, turning: 0.325, knee_left: -23.6, knee_right: -11.5, ankle_left: -1.4, ankle_right: 4.4, foot_in_air: right}
  64.6 s  feel() -> {lean_ahead_deg: 1.1, lean_left_deg: 1.1, falling_ahead_deg_s: -29.2, falling_left_deg_s: -4.4, turning: 0.201, knee_left: -20.3, knee_right: -16.3, ankle_left: -1.6, ankle_right: 5.9, foot_in_air: right}
  64.7 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 1, falling_ahead_deg_s: -23.5, falling_left_deg_s: -2.5, turning: 0.071, knee_left: -16.8, knee_right: -19.8, ankle_left: -2, ankle_right: 7.3, foot_in_air: right}
  64.7 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: 0.9, falling_ahead_deg_s: -29.6, falling_left_deg_s: -8.9, turning: -0.066, knee_left: -11.8, knee_right: -23.5, ankle_left: -1.8, ankle_right: 9.2, foot_in_air: right}
  64.7 s  feel() -> {lean_ahead_deg: -1.1, lean_left_deg: 0.8, falling_ahead_deg_s: -45, falling_left_deg_s: -3.5, turning: -0.233, knee_left: -10.1, knee_right: -29, ankle_left: -2.2, ankle_right: 11.6, foot_in_air: right}
  64.7 s  look() -> {me: [5.93, 0.17, -0.18], seen: 76 % of the map}
  64.7 s  feel() -> {lean_ahead_deg: -1.1, lean_left_deg: 0.8, falling_ahead_deg_s: -44.5, falling_left_deg_s: -2.4, turning: -0.249, knee_left: -10.5, knee_right: -28.8, ankle_left: -2.3, ankle_right: 11.6, foot_in_air: right}
  64.7 s  NOTE Arms out: catching my balance
  64.7 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  64.7 s  where() -> {x: 5.94, y: 0.183, heading: -0.19, seconds: 64.7}
  64.7 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: 0.8, falling_ahead_deg_s: -16.5, falling_left_deg_s: 4, turning: -0.275, knee_left: -11.3, knee_right: -28.9, ankle_left: -1.4, ankle_right: 10.5, foot_in_air: none}
  64.7 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: 1, falling_ahead_deg_s: 9.8, falling_left_deg_s: 9.8, turning: -0.089, knee_left: -12.4, knee_right: -26.4, ankle_left: -3.3, ankle_right: 8.5, foot_in_air: none}
  64.8 s  feel() -> {lean_ahead_deg: -1.6, lean_left_deg: 1.1, falling_ahead_deg_s: 7.1, falling_left_deg_s: 6, turning: -0.148, knee_left: -13.9, knee_right: -21.9, ankle_left: -2.4, ankle_right: 5.1, foot_in_air: none}
  64.8 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: 1.1, falling_ahead_deg_s: 7.5, falling_left_deg_s: -10.4, turning: -0.328, knee_left: -13.5, knee_right: -6.8, ankle_left: -0.1, ankle_right: -1.3, foot_in_air: none}
  64.8 s  feel() -> {lean_ahead_deg: -1.1, lean_left_deg: 1, falling_ahead_deg_s: 27.4, falling_left_deg_s: -8.7, turning: -0.342, knee_left: -12.6, knee_right: -2.4, ankle_left: 3, ankle_right: 1.3, foot_in_air: left}
  64.8 s  look() -> {me: [5.96, 0.16, -0.2], seen: 76 % of the map}
  64.8 s  feel() -> {lean_ahead_deg: -1.1, lean_left_deg: 1, falling_ahead_deg_s: 25, falling_left_deg_s: -7.9, turning: -0.367, knee_left: -13.1, knee_right: -2.2, ankle_left: 2.9, ankle_right: 0.5, foot_in_air: left}
  64.8 s  where() -> {x: 5.95, y: 0.151, heading: -0.208, seconds: 64.8}
  64.8 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 1, falling_ahead_deg_s: 43.9, falling_left_deg_s: -6.5, turning: -0.141, knee_left: -12.4, knee_right: 0.9, ankle_left: 7.3, ankle_right: 0.9, foot_in_air: left}
  64.8 s  feel() -> {lean_ahead_deg: 0.4, lean_left_deg: 0.8, falling_ahead_deg_s: 31.4, falling_left_deg_s: -13.9, turning: -0.068, knee_left: -10.6, knee_right: 3.8, ankle_left: 10.7, ankle_right: 0.5, foot_in_air: left}
  64.9 s  feel() -> {lean_ahead_deg: 1.2, lean_left_deg: 0.5, falling_ahead_deg_s: 37.4, falling_left_deg_s: -20.7, turning: 0.181, knee_left: -8, knee_right: 5.1, ankle_left: 9.7, ankle_right: -1, foot_in_air: left}
  64.9 s  feel() -> {lean_ahead_deg: 1.8, lean_left_deg: 0.2, falling_ahead_deg_s: 21.3, falling_left_deg_s: -14.5, turning: 0.093, knee_left: -10.5, knee_right: 3.6, ankle_left: 9, ankle_right: 4.2, foot_in_air: left}
  64.9 s  feel() -> {lean_ahead_deg: 2.5, lean_left_deg: 0.1, falling_ahead_deg_s: 32.4, falling_left_deg_s: 6.9, turning: 0.059, knee_left: -8.9, knee_right: -3.7, ankle_left: 8.4, ankle_right: 11.7, foot_in_air: left}
  64.9 s  look() -> {me: [5.99, 0.14, -0.2], seen: 77 % of the map}
  64.9 s  feel() -> {lean_ahead_deg: 2.5, lean_left_deg: 0.1, falling_ahead_deg_s: 32.4, falling_left_deg_s: 3.9, turning: 0.092, knee_left: -9.2, knee_right: -3.4, ankle_left: 7.5, ankle_right: 11.2, foot_in_air: left}
  64.9 s  where() -> {x: 5.98, y: 0.115, heading: -0.195, seconds: 64.9}
  64.9 s  feel() -> {lean_ahead_deg: 3.3, lean_left_deg: 0.4, falling_ahead_deg_s: 33.7, falling_left_deg_s: 21.4, turning: 0.056, knee_left: -8.2, knee_right: -16.5, ankle_left: 6, ankle_right: 12, foot_in_air: left}
  64.9 s  feel() -> {lean_ahead_deg: 4.4, lean_left_deg: 0.6, falling_ahead_deg_s: 53.4, falling_left_deg_s: 5.7, turning: 0.055, knee_left: 0.4, knee_right: -29.5, ankle_left: 3.6, ankle_right: 10.5, foot_in_air: left}
  65.0 s  feel() -> {lean_ahead_deg: 5.2, lean_left_deg: 0.7, falling_ahead_deg_s: 33.7, falling_left_deg_s: -3.6, turning: -0.08, knee_left: 1.5, knee_right: -34.6, ankle_left: 3.7, ankle_right: 8.6, foot_in_air: left}
  65.0 s  feel() -> {lean_ahead_deg: 6, lean_left_deg: 0.5, falling_ahead_deg_s: 33.4, falling_left_deg_s: -11.4, turning: 0.071, knee_left: 0.5, knee_right: -32.2, ankle_left: 5.4, ankle_right: 6.1, foot_in_air: left}
  65.0 s  feel() -> {lean_ahead_deg: 6.5, lean_left_deg: 0.3, falling_ahead_deg_s: 11.7, falling_left_deg_s: -5.7, turning: 0.354, knee_left: -0, knee_right: -24.2, ankle_left: 6.2, ankle_right: 8.3, foot_in_air: left}
  65.0 s  look() -> {me: [5.99, 0.11, -0.2], seen: 73 % of the map}
  65.0 s  feel() -> {lean_ahead_deg: 6.5, lean_left_deg: 0.3, falling_ahead_deg_s: 15.6, falling_left_deg_s: -5, turning: 0.348, knee_left: -0.3, knee_right: -25.1, ankle_left: 5.5, ankle_right: 7.9, foot_in_air: left}
  65.0 s  where() -> {x: 5.99, y: 0.09, heading: -0.176, seconds: 65}
  65.0 s  feel() -> {lean_ahead_deg: 6.6, lean_left_deg: 0.2, falling_ahead_deg_s: -0.8, falling_left_deg_s: -5.5, turning: 0.199, knee_left: 1.2, knee_right: -20.4, ankle_left: 3.3, ankle_right: 10.2, foot_in_air: left}
  65.0 s  feel() -> {lean_ahead_deg: 6.6, lean_left_deg: 0.1, falling_ahead_deg_s: -0.2, falling_left_deg_s: -4.1, turning: -0.005, knee_left: -0.2, knee_right: -16.6, ankle_left: 3.9, ankle_right: 13.9, foot_in_air: left}
  65.1 s  feel() -> {lean_ahead_deg: 6.2, lean_left_deg: -0.1, falling_ahead_deg_s: -29.2, falling_left_deg_s: -9.6, turning: -0.124, knee_left: -1.9, knee_right: -14.5, ankle_left: 5.5, ankle_right: 15.4, foot_in_air: left}
  65.1 s  feel() -> {lean_ahead_deg: 5.5, lean_left_deg: -0.2, falling_ahead_deg_s: -38, falling_left_deg_s: -4.7, turning: 0.033, knee_left: -6.9, knee_right: -12.5, ankle_left: 5.1, ankle_right: 14.4, foot_in_air: left}
  65.1 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: -0.3, falling_ahead_deg_s: -40.9, falling_left_deg_s: -6.4, turning: -0.141, knee_left: -10.1, knee_right: -14.2, ankle_left: 4.4, ankle_right: 15.3, foot_in_air: left}
  65.1 s  look() -> {me: [5.98, 0.09, -0.19], seen: 72 % of the map}
  65.1 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: -0.3, falling_ahead_deg_s: -39.7, falling_left_deg_s: -5.6, turning: -0.124, knee_left: -8.6, knee_right: -13.5, ankle_left: 5.1, ankle_right: 15.6, foot_in_air: left}
  65.1 s  where() -> {x: 5.99, y: 0.101, heading: -0.18, seconds: 65.1}
  65.1 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: -0.4, falling_ahead_deg_s: -32.9, falling_left_deg_s: -4.3, turning: -0.325, knee_left: -12.9, knee_right: -13.7, ankle_left: 5.1, ankle_right: 13.6, foot_in_air: left}
  65.1 s  feel() -> {lean_ahead_deg: 3.3, lean_left_deg: -0.4, falling_ahead_deg_s: -30, falling_left_deg_s: -3.6, turning: -0.334, knee_left: -17.3, knee_right: -12.7, ankle_left: 5.3, ankle_right: 12.6, foot_in_air: left}
  65.2 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.6, falling_ahead_deg_s: -9.7, falling_left_deg_s: -8.6, turning: -0.273, knee_left: -15.5, knee_right: -10.5, ankle_left: 2.1, ankle_right: 11.6, foot_in_air: left}
  65.2 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.6, falling_ahead_deg_s: -0.8, falling_left_deg_s: 2.8, turning: -0.007, knee_left: -9.1, knee_right: -9.9, ankle_left: -1, ankle_right: 10.6, foot_in_air: left}
  65.2 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.5, falling_ahead_deg_s: -7.2, falling_left_deg_s: 5.6, turning: 0.223, knee_left: -2.6, knee_right: -12.4, ankle_left: -0.6, ankle_right: 8.6, foot_in_air: left}
  65.2 s  look() -> {me: [5.99, 0.09, -0.19], seen: 74 % of the map}
  65.2 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.5, falling_ahead_deg_s: -7.5, falling_left_deg_s: 7.3, turning: 0.235, knee_left: -1.8, knee_right: -13.2, ankle_left: -1, ankle_right: 8.8, foot_in_air: left}
```
