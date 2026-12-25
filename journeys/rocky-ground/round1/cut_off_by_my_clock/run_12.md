# Ground 12: code error

After 56 s: 75 % of the way done, 1.7 m left. No rock, hole or loose stone was touched in the last two seconds. Most lean 7 deg. Error: my code computed too long without moving

```
   0.0 s  look() -> {me: [-0.0, 0.01, -0.01], seen: 76 % of the map}
   0.0 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 0.5, falling_ahead_deg_s: 1.1, falling_left_deg_s: -4.3, turning: 0.014, knee_left: -15.1, knee_right: -2, ankle_left: 0.8, ankle_right: 11.7, foot_in_air: none}
   0.0 s  NOTE eyes: I see the orange pole, too far to measure
   0.0 s  arms(left=[0.2, 0.35, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.35, 0.0, 0.3, 0.0, 0.0, 0.0])
   0.0 s  hands(0.5, 0.5)
   0.0 s  where() -> {x: 0.003, y: 0.014, heading: 0.009, seconds: 0}
   0.0 s  steps(lift=0.12, period=1.1, crouch=0)
   0.5 s  feel() -> {lean_ahead_deg: 4, lean_left_deg: 0.8, falling_ahead_deg_s: -21.3, falling_left_deg_s: 2.2, turning: 0.035, knee_left: -14.6, knee_right: -1.1, ankle_left: 1.7, ankle_right: 11.1, foot_in_air: none}
   0.5 s  look() -> {me: [-0.0, 0.02, 0.01], seen: 76 % of the map}
   0.5 s  where() -> {x: -0.017, y: 0.014, heading: 0.004, seconds: 0.5}
   1.0 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 0.7, falling_ahead_deg_s: 1.7, falling_left_deg_s: -0.6, turning: 0.026, knee_left: -14, knee_right: -1.1, ankle_left: 0.8, ankle_right: 12.4, foot_in_air: none}
   1.0 s  look() -> {me: [0.0, 0.01, 0.02], seen: 76 % of the map}
   1.0 s  where() -> {x: 0.01, y: 0.018, heading: 0.008, seconds: 1}
   1.0 s  NOTE legs: first careful steps
   1.0 s  foot_height(0, 0)
   1.0 s  walk(0.15, 0, -0.15)
   1.5 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 1.1, falling_ahead_deg_s: -17.8, falling_left_deg_s: -5.5, turning: -0.049, knee_left: -11.2, knee_right: -7.4, ankle_left: 10.2, ankle_right: 13.5, foot_in_air: left}
   1.5 s  look() -> {me: [0.0, 0.03, -0.02], seen: 75 % of the map}
   1.5 s  where() -> {x: -0.009, y: 0.006, heading: -0.016, seconds: 1.5}
   1.8 s  walk(0.15, -0.05, -0.15)
   1.9 s  NOTE Arms out: catching my balance
   1.9 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
   1.9 s  walk(0.15, 0, -0.15)
   2.0 s  feel() -> {lean_ahead_deg: 0.4, lean_left_deg: 0.2, falling_ahead_deg_s: -18.8, falling_left_deg_s: -3.4, turning: 0.046, knee_left: -31.3, knee_right: 1.3, ankle_left: 2.5, ankle_right: -0.7, foot_in_air: right}
   2.0 s  look() -> {me: [-0.02, -0.03, -0.04], seen: 76 % of the map}
   ... 589 lines left out ...
  47.6 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.7 s  arms(left=[0.2, 0.52, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.52, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.7 s  walk(0.25, 0, 0.15)
  47.8 s  arms(left=[0.2, 0.49, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.49, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.9 s  arms(left=[0.2, 0.46, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.46, 0.0, 0.3, 0.0, 0.0, 0.0])
  48.0 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: -0.8, falling_ahead_deg_s: -11.8, falling_left_deg_s: -2.3, turning: 0.272, knee_left: -22.4, knee_right: 0.3, ankle_left: -5.9, ankle_right: 10.5, foot_in_air: right}
  48.0 s  look() -> {me: [3.63, 0.15, 0.56], seen: 75 % of the map}
  48.0 s  arms(left=[0.2, 0.43, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.43, 0.0, 0.3, 0.0, 0.0, 0.0])
  48.0 s  where() -> {x: 3.65, y: 0.106, heading: 0.556, seconds: 48}
  48.1 s  NOTE Arms out: catching my balance
  48.1 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  48.1 s  walk(0.25, 0, 0)
  48.4 s  walk(0.22, 0.05, 0)
  48.5 s  feel() -> {lean_ahead_deg: 5.1, lean_left_deg: -1.2, falling_ahead_deg_s: 55.7, falling_left_deg_s: -12, turning: 0.04, knee_left: 0.9, knee_right: -22.2, ankle_left: -0.6, ankle_right: 8.5, foot_in_air: left}
  48.5 s  look() -> {me: [3.81, 0.11, 0.63], seen: 72 % of the map}
  48.5 s  where() -> {x: 3.81, y: 0.078, heading: 0.644, seconds: 48.5}
  48.8 s  walk(0.22, 0.1, 0)
  48.9 s  walk(0.22, 0.05, 0)
  49.0 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 0.4, falling_ahead_deg_s: 46, falling_left_deg_s: 6.8, turning: -0.372, knee_left: -28.6, knee_right: -5.8, ankle_left: -3, ankle_right: 6.2, foot_in_air: right}
  49.0 s  look() -> {me: [3.84, 0.18, 0.61], seen: 75 % of the map}
  49.0 s  where() -> {x: 3.85, y: 0.187, heading: 0.605, seconds: 49}
  49.1 s  walk(0.22, 0, 0)
  49.4 s  walk(0.22, 0.05, -0.15)
  49.5 s  feel() -> {lean_ahead_deg: 0.1, lean_left_deg: 0.3, falling_ahead_deg_s: 25.7, falling_left_deg_s: -16, turning: -0.06, knee_left: -0.9, knee_right: -7.7, ankle_left: 3.7, ankle_right: 29.6, foot_in_air: left}
  49.5 s  look() -> {me: [3.94, 0.23, 0.62], seen: 74 % of the map}
  49.5 s  where() -> {x: 3.94, y: 0.21, heading: 0.623, seconds: 49.5}
  49.6 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  49.7 s  NOTE Arms out: catching my balance
  49.7 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  50.0 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: -0.5, falling_ahead_deg_s: 15.2, falling_left_deg_s: 7.2, turning: 0.012, knee_left: -4.5, knee_right: -24.2, ankle_left: 10.3, ankle_right: -1.4, foot_in_air: right}
  50.0 s  look() -> {me: [3.93, 0.24, 0.57], seen: 74 % of the map}
  50.0 s  where() -> {x: 3.92, y: 0.252, heading: 0.565, seconds: 50}
  50.1 s  walk(0.22, 0, -0.15)
  50.5 s  feel() -> {lean_ahead_deg: -2.6, lean_left_deg: 1.1, falling_ahead_deg_s: 13.3, falling_left_deg_s: -12, turning: -0.353, knee_left: -25.5, knee_right: -12.6, ankle_left: -8.7, ankle_right: 1.3, foot_in_air: none}
  50.5 s  look() -> {me: [3.95, 0.28, 0.52], seen: 75 % of the map}
  50.5 s  where() -> {x: 3.92, y: 0.284, heading: 0.515, seconds: 50.5}
  50.6 s  walk(0.22, 0.05, -0.15)
  50.9 s  walk(0.22, 0.1, -0.15)
  51.0 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: -0.8, falling_ahead_deg_s: -15.9, falling_left_deg_s: 2.5, turning: -0.288, knee_left: 1.7, knee_right: -39.1, ankle_left: -0.6, ankle_right: -3.4, foot_in_air: left}
  51.0 s  look() -> {me: [4.0, 0.27, 0.43], seen: 78 % of the map}
  51.0 s  where() -> {x: 3.98, y: 0.272, heading: 0.431, seconds: 51}
  51.0 s  walk(0.22, 0.05, -0.15)
  51.1 s  walk(0.25, 0, -0.15)
  51.5 s  feel() -> {lean_ahead_deg: -0.5, lean_left_deg: 1.5, falling_ahead_deg_s: -48.6, falling_left_deg_s: -3.3, turning: -0.35, knee_left: -28.2, knee_right: -11.3, ankle_left: -7.9, ankle_right: 1.8, foot_in_air: right}
  51.5 s  look() -> {me: [4.03, 0.38, 0.36], seen: 78 % of the map}
  51.5 s  where() -> {x: 4, y: 0.386, heading: 0.382, seconds: 51.5}
  51.6 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  51.7 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  51.7 s  walk(0.22, 0.05, -0.15)
  51.8 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  51.8 s  walk(0.25, 0, -0.15)
  51.9 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  51.9 s  walk(0.22, 0, -0.15)
  52.0 s  feel() -> {lean_ahead_deg: 0.8, lean_left_deg: -0.6, falling_ahead_deg_s: -41.8, falling_left_deg_s: -1.2, turning: -0.416, knee_left: -8.5, knee_right: -27.7, ankle_left: 4.8, ankle_right: -2.6, foot_in_air: left}
  52.0 s  look() -> {me: [4.08, 0.34, 0.25], seen: 80 % of the map}
  52.0 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  52.0 s  where() -> {x: 4.07, y: 0.322, heading: 0.26, seconds: 52}
  52.0 s  walk(0.22, 0.1, -0.15)
  52.1 s  arms(left=[0.2, 0.52, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.52, 0.0, 0.3, 0.0, 0.0, 0.0])
  52.1 s  walk(0.25, 0, -0.15)
  52.2 s  arms(left=[0.2, 0.49, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.49, 0.0, 0.3, 0.0, 0.0, 0.0])
  52.3 s  arms(left=[0.2, 0.46, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.46, 0.0, 0.3, 0.0, 0.0, 0.0])
  52.4 s  arms(left=[0.2, 0.43, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.43, 0.0, 0.3, 0.0, 0.0, 0.0])
  52.5 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 1.6, falling_ahead_deg_s: -24.5, falling_left_deg_s: 2.8, turning: 0.261, knee_left: -26.3, knee_right: -7.9, ankle_left: -5, ankle_right: 4.8, foot_in_air: right}
  52.5 s  look() -> {me: [4.15, 0.44, 0.22], seen: 79 % of the map}
  52.5 s  NOTE Arms out: catching my balance
  52.5 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  52.5 s  where() -> {x: 4.17, y: 0.449, heading: 0.22, seconds: 52.5}
  53.0 s  feel() -> {lean_ahead_deg: 5.6, lean_left_deg: -1, falling_ahead_deg_s: -26.4, falling_left_deg_s: -4, turning: -0.145, knee_left: -2.9, knee_right: -14, ankle_left: 8.9, ankle_right: 2.4, foot_in_air: left}
  53.0 s  look() -> {me: [4.29, 0.39, 0.16], seen: 76 % of the map}
  53.0 s  where() -> {x: 4.28, y: 0.368, heading: 0.163, seconds: 53}
  53.0 s  walk(0.25, 0, 0)
  53.4 s  walk(0.25, 0, -0.15)
  53.5 s  feel() -> {lean_ahead_deg: 3.5, lean_left_deg: 1.4, falling_ahead_deg_s: 21, falling_left_deg_s: 5.8, turning: 0.168, knee_left: -23.8, knee_right: -1.4, ankle_left: -6.8, ankle_right: 7.5, foot_in_air: right}
  53.5 s  look() -> {me: [4.38, 0.48, 0.08], seen: 79 % of the map}
  53.5 s  where() -> {x: 4.38, y: 0.468, heading: 0.095, seconds: 53.5}
  54.0 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: -0.3, falling_ahead_deg_s: 27.2, falling_left_deg_s: -12, turning: -0.125, knee_left: 1.4, knee_right: -21.6, ankle_left: 5.6, ankle_right: 7.2, foot_in_air: left}
  54.0 s  look() -> {me: [4.53, 0.42, 0.07], seen: 76 % of the map}
  54.0 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  54.0 s  where() -> {x: 4.54, y: 0.42, heading: 0.066, seconds: 54}
  54.0 s  walk(0.25, 0, 0)
  54.1 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  54.2 s  feel() -> {lean_ahead_deg: 1.8, lean_left_deg: -0.8, falling_ahead_deg_s: -16.4, falling_left_deg_s: 2.1, turning: -0.316, knee_left: 0.5, knee_right: -27.3, ankle_left: 1.3, ankle_right: 6.5, foot_in_air: left}
  54.2 s  feel() -> {lean_ahead_deg: 1.4, lean_left_deg: -0.8, falling_ahead_deg_s: -27.3, falling_left_deg_s: -2.7, turning: -0.464, knee_left: 0.8, knee_right: -29.3, ankle_left: 0.5, ankle_right: 3.3, foot_in_air: left}
  54.2 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: -0.8, falling_ahead_deg_s: -26.1, falling_left_deg_s: -1, turning: -0.218, knee_left: 1.9, knee_right: -27.9, ankle_left: 0.3, ankle_right: 4.9, foot_in_air: left}
  54.2 s  look() -> {me: [4.59, 0.42, 0.01], seen: 78 % of the map}
  54.2 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: -0.8, falling_ahead_deg_s: -25.5, falling_left_deg_s: -1.2, turning: -0.234, knee_left: 2.5, knee_right: -28.4, ankle_left: 0.1, ankle_right: 5.6, foot_in_air: left}
  54.2 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  54.2 s  where() -> {x: 4.58, y: 0.436, heading: 0.003, seconds: 54.2}
  54.2 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: -0.8, falling_ahead_deg_s: -29.6, falling_left_deg_s: 0.5, turning: -0.182, knee_left: 2.6, knee_right: -30.8, ankle_left: -0.1, ankle_right: 4.5, foot_in_air: left}
  54.2 s  feel() -> {lean_ahead_deg: -0.4, lean_left_deg: -0.7, falling_ahead_deg_s: -31.9, falling_left_deg_s: 3.8, turning: -0.215, knee_left: 2.5, knee_right: -33.8, ankle_left: 0.3, ankle_right: 4.1, foot_in_air: left}
  54.3 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: -0.6, falling_ahead_deg_s: -7.8, falling_left_deg_s: 8.7, turning: -0.065, knee_left: 4.2, knee_right: -32.6, ankle_left: 0.2, ankle_right: 4.9, foot_in_air: left}
  54.3 s  feel() -> {lean_ahead_deg: -1, lean_left_deg: -0.5, falling_ahead_deg_s: -9.2, falling_left_deg_s: 12.3, turning: -0.159, knee_left: 5.8, knee_right: -32.6, ankle_left: -1.3, ankle_right: 5.5, foot_in_air: none}
  54.3 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: -0.4, falling_ahead_deg_s: -5.2, falling_left_deg_s: 2.6, turning: -0.463, knee_left: 6, knee_right: -28.4, ankle_left: -0.8, ankle_right: 7.6, foot_in_air: none}
  54.3 s  look() -> {me: [4.6, 0.46, -0.01], seen: 78 % of the map}
  54.3 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: -0.4, falling_ahead_deg_s: -8.2, falling_left_deg_s: 3.5, turning: -0.466, knee_left: 6.1, knee_right: -28.9, ankle_left: -0.5, ankle_right: 7.3, foot_in_air: none}
  54.3 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  54.3 s  where() -> {x: 4.61, y: 0.44, heading: -0.011, seconds: 54.3}
  54.3 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: -0.4, falling_ahead_deg_s: -6.9, falling_left_deg_s: 10.4, turning: -0.352, knee_left: 5.7, knee_right: -27.7, ankle_left: 0.1, ankle_right: 8.1, foot_in_air: none}
  54.3 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: -0.1, falling_ahead_deg_s: -9.9, falling_left_deg_s: 19.1, turning: -0.341, knee_left: 7.2, knee_right: -28.3, ankle_left: 0.6, ankle_right: 9.8, foot_in_air: none}
  54.4 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 0.3, falling_ahead_deg_s: -7.8, falling_left_deg_s: 30, turning: -0.2, knee_left: 6.7, knee_right: -25.1, ankle_left: 0.8, ankle_right: 9.7, foot_in_air: right}
  54.4 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 1, falling_ahead_deg_s: 0.8, falling_left_deg_s: 35, turning: -0.032, knee_left: 1.6, knee_right: -23.7, ankle_left: 6.9, ankle_right: 7.4, foot_in_air: right}
  54.4 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: 1.2, falling_ahead_deg_s: 24.9, falling_left_deg_s: -4.8, turning: -0.149, knee_left: -3.2, knee_right: -20.1, ankle_left: 17.2, ankle_right: 7.6, foot_in_air: right}
  54.4 s  look() -> {me: [4.62, 0.46, -0.05], seen: 78 % of the map}
  54.4 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: 1.2, falling_ahead_deg_s: 25.8, falling_left_deg_s: -4.1, turning: -0.155, knee_left: -5, knee_right: -21.1, ankle_left: 16.1, ankle_right: 7.1, foot_in_air: right}
  54.4 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  54.4 s  where() -> {x: 4.64, y: 0.476, heading: -0.027, seconds: 54.4}
  54.4 s  feel() -> {lean_ahead_deg: -1, lean_left_deg: 0.9, falling_ahead_deg_s: 32, falling_left_deg_s: -31.2, turning: 0.084, knee_left: -13.3, knee_right: -16, ankle_left: 10.9, ankle_right: 5.8, foot_in_air: right}
  54.4 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 0.4, falling_ahead_deg_s: 30.9, falling_left_deg_s: -16.9, turning: 0.051, knee_left: -28.7, knee_right: -5.3, ankle_left: 1.7, ankle_right: 4.6, foot_in_air: right}
  54.5 s  feel() -> {lean_ahead_deg: 0.4, lean_left_deg: 0.4, falling_ahead_deg_s: 30.8, falling_left_deg_s: 14.1, turning: 0.098, knee_left: -32.7, knee_right: -2.5, ankle_left: -3.9, ankle_right: 5.6, foot_in_air: right}
  54.5 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0.9, falling_ahead_deg_s: 24.6, falling_left_deg_s: 31.7, turning: 0.257, knee_left: -33.8, knee_right: -0.9, ankle_left: -7.9, ankle_right: 6.2, foot_in_air: right}
  54.5 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 1.4, falling_ahead_deg_s: 25.5, falling_left_deg_s: 20.6, turning: 0.022, knee_left: -27.8, knee_right: -1.7, ankle_left: -7.9, ankle_right: 5, foot_in_air: right}
  54.5 s  look() -> {me: [4.67, 0.52, -0.04], seen: 79 % of the map}
  54.5 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 1.4, falling_ahead_deg_s: 25, falling_left_deg_s: 19.1, turning: -0.008, knee_left: -28.5, knee_right: -0.7, ankle_left: -8.7, ankle_right: 4.3, foot_in_air: right}
  54.5 s  arms(left=[0.2, 0.52, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.52, 0.0, 0.3, 0.0, 0.0, 0.0])
  54.5 s  where() -> {x: 4.66, y: 0.525, heading: -0.033, seconds: 54.5}
  54.5 s  walk(0.25, 0, -0.15)
  54.5 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: 1.7, falling_ahead_deg_s: 39.5, falling_left_deg_s: 16.7, turning: 0.099, knee_left: -25.5, knee_right: -1, ankle_left: -7.9, ankle_right: 3.9, foot_in_air: right}
  54.5 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 1.9, falling_ahead_deg_s: 54.6, falling_left_deg_s: 11.8, turning: 0.06, knee_left: -24.6, knee_right: -2.2, ankle_left: -7.5, ankle_right: 3.5, foot_in_air: right}
  54.6 s  feel() -> {lean_ahead_deg: 4.4, lean_left_deg: 2, falling_ahead_deg_s: 38.5, falling_left_deg_s: -0.6, turning: -0.022, knee_left: -24.2, knee_right: -1.3, ankle_left: -7.6, ankle_right: 3.6, foot_in_air: right}
  54.6 s  feel() -> {lean_ahead_deg: 4.9, lean_left_deg: 1.9, falling_ahead_deg_s: 10.3, falling_left_deg_s: 1, turning: 0.28, knee_left: -23.1, knee_right: -2.7, ankle_left: -7.4, ankle_right: 4.9, foot_in_air: right}
  54.6 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: 1.9, falling_ahead_deg_s: -17.1, falling_left_deg_s: 0, turning: 0.259, knee_left: -24.6, knee_right: -4.8, ankle_left: -8.6, ankle_right: 5.9, foot_in_air: right}
  54.6 s  look() -> {me: [4.69, 0.52, -0.01], seen: 78 % of the map}
  54.6 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: 1.9, falling_ahead_deg_s: -17.6, falling_left_deg_s: -0.8, turning: 0.298, knee_left: -24.7, knee_right: -4.3, ankle_left: -9.8, ankle_right: 6.7, foot_in_air: right}
  54.6 s  arms(left=[0.2, 0.49, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.49, 0.0, 0.3, 0.0, 0.0, 0.0])
  54.6 s  where() -> {x: 4.69, y: 0.512, heading: -0.019, seconds: 54.6}
  54.6 s  feel() -> {lean_ahead_deg: 4.5, lean_left_deg: 2, falling_ahead_deg_s: -9.4, falling_left_deg_s: 9.2, turning: 0.182, knee_left: -25.1, knee_right: -4.6, ankle_left: -10.1, ankle_right: 3.9, foot_in_air: right}
  54.6 s  feel() -> {lean_ahead_deg: 4.4, lean_left_deg: 2.1, falling_ahead_deg_s: -14.8, falling_left_deg_s: 4.1, turning: 0.146, knee_left: -25.4, knee_right: -4.6, ankle_left: -10.1, ankle_right: 0.5, foot_in_air: right}
  54.7 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: 2.2, falling_ahead_deg_s: -16.5, falling_left_deg_s: 4.2, turning: -0.021, knee_left: -25.2, knee_right: -3.1, ankle_left: -7.8, ankle_right: -1.1, foot_in_air: right}
  54.7 s  feel() -> {lean_ahead_deg: 3.2, lean_left_deg: 2.2, falling_ahead_deg_s: -54.8, falling_left_deg_s: -6.5, turning: 0.025, knee_left: -28, knee_right: -1.9, ankle_left: -5.6, ankle_right: -1.3, foot_in_air: right}
  54.7 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: 2.1, falling_ahead_deg_s: -44.1, falling_left_deg_s: -1.5, turning: 0.063, knee_left: -29.1, knee_right: -0.4, ankle_left: -7, ankle_right: -0.5, foot_in_air: right}
  54.7 s  look() -> {me: [4.72, 0.53, -0.01], seen: 77 % of the map}
  54.7 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: 2.1, falling_ahead_deg_s: -43.3, falling_left_deg_s: 0.2, turning: 0.069, knee_left: -30.1, knee_right: 0.1, ankle_left: -7.5, ankle_right: 0.2, foot_in_air: right}
  54.7 s  NOTE Arms out: catching my balance
  54.7 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  54.7 s  where() -> {x: 4.68, y: 0.517, heading: -0.013, seconds: 54.7}
  54.7 s  feel() -> {lean_ahead_deg: 1.4, lean_left_deg: 2.1, falling_ahead_deg_s: -46.7, falling_left_deg_s: 1.3, turning: 0.095, knee_left: -34.2, knee_right: 0.6, ankle_left: -6.9, ankle_right: -0.3, foot_in_air: right}
  54.7 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: 2.1, falling_ahead_deg_s: -36.7, falling_left_deg_s: 0.9, turning: -0.002, knee_left: -35.3, knee_right: 0.5, ankle_left: -5.2, ankle_right: 0.7, foot_in_air: right}
  54.8 s  feel() -> {lean_ahead_deg: 0.2, lean_left_deg: 2, falling_ahead_deg_s: -14.6, falling_left_deg_s: -8.4, turning: -0.049, knee_left: -38, knee_right: 2.1, ankle_left: -6.2, ankle_right: -0.3, foot_in_air: right}
  54.8 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 1.9, falling_ahead_deg_s: -21.9, falling_left_deg_s: -9.4, turning: 0.051, knee_left: -38.9, knee_right: 2.4, ankle_left: -7.5, ankle_right: 0.3, foot_in_air: right}
  54.8 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 1.7, falling_ahead_deg_s: -11.6, falling_left_deg_s: -3.7, turning: 0.107, knee_left: -36.3, knee_right: 4.1, ankle_left: -5.8, ankle_right: 0.4, foot_in_air: right}
  54.8 s  look() -> {me: [4.75, 0.51, 0.0], seen: 79 % of the map}
  54.8 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 1.7, falling_ahead_deg_s: -10.5, falling_left_deg_s: -5.5, turning: 0.075, knee_left: -36.5, knee_right: 3.9, ankle_left: -5.6, ankle_right: 0.5, foot_in_air: right}
  54.8 s  where() -> {x: 4.74, y: 0.513, heading: 0.001, seconds: 54.8}
  54.8 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: 1.6, falling_ahead_deg_s: -13, falling_left_deg_s: -9.1, turning: 0.245, knee_left: -35.4, knee_right: 4.4, ankle_left: -2.6, ankle_right: 1, foot_in_air: none}
  54.8 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: 1.4, falling_ahead_deg_s: -11.2, falling_left_deg_s: -17, turning: -0.044, knee_left: -36, knee_right: 5, ankle_left: -2.5, ankle_right: 0.2, foot_in_air: none}
  54.9 s  feel() -> {lean_ahead_deg: -1.6, lean_left_deg: 1.1, falling_ahead_deg_s: -6.8, falling_left_deg_s: -15.3, turning: 0.135, knee_left: -33.3, knee_right: 5.7, ankle_left: -0.6, ankle_right: -0.2, foot_in_air: none}
  54.9 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.8, falling_ahead_deg_s: -7.5, falling_left_deg_s: -25.3, turning: 0.145, knee_left: -29.9, knee_right: 5.2, ankle_left: 1.8, ankle_right: 0.6, foot_in_air: none}
  54.9 s  feel() -> {lean_ahead_deg: -2.1, lean_left_deg: 0.4, falling_ahead_deg_s: -7.1, falling_left_deg_s: -28.7, turning: 0.263, knee_left: -27, knee_right: 5.8, ankle_left: 4, ankle_right: -0.8, foot_in_air: left}
  54.9 s  look() -> {me: [4.79, 0.49, -0.01], seen: 79 % of the map}
  54.9 s  feel() -> {lean_ahead_deg: -2.1, lean_left_deg: 0.4, falling_ahead_deg_s: -8.3, falling_left_deg_s: -27.7, turning: 0.288, knee_left: -27.7, knee_right: 5.4, ankle_left: 4.4, ankle_right: 0.9, foot_in_air: left}
  54.9 s  where() -> {x: 4.78, y: 0.506, heading: 0.007, seconds: 54.9}
  54.9 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: -0.1, falling_ahead_deg_s: 15, falling_left_deg_s: -25.6, turning: 0.076, knee_left: -25.7, knee_right: 5, ankle_left: 4.6, ankle_right: 0.4, foot_in_air: left}
  54.9 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: -0.3, falling_ahead_deg_s: 30.2, falling_left_deg_s: 6.9, turning: 0.167, knee_left: -25.9, knee_right: -5.4, ankle_left: 2.9, ankle_right: 18.6, foot_in_air: left}
  55.0 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: -0.1, falling_ahead_deg_s: 45.9, falling_left_deg_s: 13.3, turning: -0.149, knee_left: -21.3, knee_right: -5.7, ankle_left: 2.3, ankle_right: 21.1, foot_in_air: left}
  55.0 s  feel() -> {lean_ahead_deg: 0.2, lean_left_deg: 0.2, falling_ahead_deg_s: 35.9, falling_left_deg_s: 19.3, turning: -0.045, knee_left: -15.4, knee_right: -16.9, ankle_left: 1.1, ankle_right: 16.8, foot_in_air: left}
  55.0 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: 0.3, falling_ahead_deg_s: 56, falling_left_deg_s: 3.6, turning: -0.121, knee_left: -7.7, knee_right: -23.4, ankle_left: 0.4, ankle_right: 9, foot_in_air: left}
  55.0 s  look() -> {me: [4.79, 0.46, 0.0], seen: 79 % of the map}
  55.0 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: 0.3, falling_ahead_deg_s: 56.1, falling_left_deg_s: 3.7, turning: -0.134, knee_left: -7.3, knee_right: -23.5, ankle_left: 0.6, ankle_right: 8.2, foot_in_air: left}
  55.0 s  where() -> {x: 4.82, y: 0.461, heading: 0.013, seconds: 55}
  55.0 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 0.2, falling_ahead_deg_s: 72.1, falling_left_deg_s: -10.4, turning: 0.078, knee_left: -1.9, knee_right: -22.9, ankle_left: 2.1, ankle_right: 5.7, foot_in_air: left}
  55.0 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: -0, falling_ahead_deg_s: 47.8, falling_left_deg_s: -12.4, turning: -0.111, knee_left: 1.2, knee_right: -23.9, ankle_left: 4.3, ankle_right: 3.2, foot_in_air: left}
  55.1 s  feel() -> {lean_ahead_deg: 4.8, lean_left_deg: -0.3, falling_ahead_deg_s: 36.5, falling_left_deg_s: -17.3, turning: -0.336, knee_left: 1.3, knee_right: -22.4, ankle_left: 5.9, ankle_right: 2.3, foot_in_air: left}
  55.1 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: -0.5, falling_ahead_deg_s: 28.1, falling_left_deg_s: -12.3, turning: -0.393, knee_left: -0.5, knee_right: -19.1, ankle_left: 7.6, ankle_right: 3.1, foot_in_air: left}
  55.1 s  feel() -> {lean_ahead_deg: 5.8, lean_left_deg: -0.6, falling_ahead_deg_s: 12.2, falling_left_deg_s: -4.5, turning: -0.256, knee_left: -0.8, knee_right: -15.2, ankle_left: 8.3, ankle_right: 3.6, foot_in_air: left}
  55.1 s  look() -> {me: [4.83, 0.45, -0.0], seen: 75 % of the map}
  55.1 s  feel() -> {lean_ahead_deg: 5.8, lean_left_deg: -0.6, falling_ahead_deg_s: 12.5, falling_left_deg_s: -4.6, turning: -0.293, knee_left: -0.8, knee_right: -14.6, ankle_left: 7.6, ankle_right: 3.4, foot_in_air: left}
  55.1 s  where() -> {x: 4.85, y: 0.451, heading: -0.008, seconds: 55.1}
  55.1 s  walk(0.25, 0, 0)
  55.1 s  feel() -> {lean_ahead_deg: 5.9, lean_left_deg: -0.6, falling_ahead_deg_s: 0.8, falling_left_deg_s: 1.9, turning: -0.196, knee_left: -0.6, knee_right: -13.1, ankle_left: 9.4, ankle_right: 4.2, foot_in_air: left}
  55.1 s  feel() -> {lean_ahead_deg: 5.9, lean_left_deg: -0.5, falling_ahead_deg_s: -8.2, falling_left_deg_s: 2.3, turning: -0.238, knee_left: -4.2, knee_right: -11.1, ankle_left: 11.1, ankle_right: 5.7, foot_in_air: left}
  55.2 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: -0.5, falling_ahead_deg_s: -33.7, falling_left_deg_s: -5.1, turning: -0.198, knee_left: -6.2, knee_right: -11.3, ankle_left: 9.7, ankle_right: 6.6, foot_in_air: left}
  55.2 s  feel() -> {lean_ahead_deg: 4.6, lean_left_deg: -0.6, falling_ahead_deg_s: -40.4, falling_left_deg_s: -7, turning: -0.332, knee_left: -8.1, knee_right: -12.2, ankle_left: 9.4, ankle_right: 8, foot_in_air: left}
  55.2 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: -0.8, falling_ahead_deg_s: -30.5, falling_left_deg_s: -11.8, turning: -0.435, knee_left: -11, knee_right: -13.3, ankle_left: 6, ankle_right: 8.9, foot_in_air: left}
  55.2 s  look() -> {me: [4.89, 0.46, -0.04], seen: 75 % of the map}
  55.2 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: -0.8, falling_ahead_deg_s: -30.4, falling_left_deg_s: -13.5, turning: -0.447, knee_left: -9.4, knee_right: -13.6, ankle_left: 6, ankle_right: 9.3, foot_in_air: left}
  55.2 s  where() -> {x: 4.88, y: 0.47, heading: -0.023, seconds: 55.2}
  55.2 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: -0.9, falling_ahead_deg_s: -26.4, falling_left_deg_s: -2.5, turning: -0.4, knee_left: -3.6, knee_right: -16.5, ankle_left: -2.2, ankle_right: 9.9, foot_in_air: left}
  55.2 s  feel() -> {lean_ahead_deg: 2.8, lean_left_deg: -0.9, falling_ahead_deg_s: -33, falling_left_deg_s: 1.6, turning: -0.428, knee_left: -2.6, knee_right: -21, ankle_left: 0, ankle_right: 11.1, foot_in_air: left}
  55.3 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: -0.9, falling_ahead_deg_s: -32.6, falling_left_deg_s: -1, turning: -0.374, knee_left: -0.8, knee_right: -24.3, ankle_left: 0.2, ankle_right: 9.4, foot_in_air: left}
  55.3 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: -0.8, falling_ahead_deg_s: -18.4, falling_left_deg_s: 1.9, turning: -0.282, knee_left: -0.1, knee_right: -27.3, ankle_left: -1, ankle_right: 7.2, foot_in_air: left}
  55.3 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: -0.8, falling_ahead_deg_s: -8.9, falling_left_deg_s: -1.7, turning: -0.424, knee_left: 0.9, knee_right: -28.7, ankle_left: -0.1, ankle_right: 4.8, foot_in_air: left}
  55.3 s  look() -> {me: [4.87, 0.46, -0.06], seen: 78 % of the map}
  55.3 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: -0.8, falling_ahead_deg_s: -7.5, falling_left_deg_s: -0, turning: -0.395, knee_left: 0.8, knee_right: -28.7, ankle_left: -0.2, ankle_right: 6.2, foot_in_air: left}
  55.3 s  where() -> {x: 4.89, y: 0.461, heading: -0.064, seconds: 55.3}
  55.3 s  feel() -> {lean_ahead_deg: 1.4, lean_left_deg: -0.9, falling_ahead_deg_s: -14.8, falling_left_deg_s: -2.8, turning: -0.397, knee_left: 2, knee_right: -29.8, ankle_left: 0.1, ankle_right: 6, foot_in_air: left}
  55.3 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: -1, falling_ahead_deg_s: -24, falling_left_deg_s: -1.9, turning: -0.196, knee_left: 2.5, knee_right: -31, ankle_left: -0.2, ankle_right: 4.7, foot_in_air: left}
  55.4 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: -0.9, falling_ahead_deg_s: -29, falling_left_deg_s: 6.4, turning: -0.306, knee_left: 2.7, knee_right: -30.3, ankle_left: -0.1, ankle_right: 4.5, foot_in_air: left}
  55.4 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: -0.9, falling_ahead_deg_s: -17.2, falling_left_deg_s: 6, turning: -0.672, knee_left: 5.8, knee_right: -28.3, ankle_left: -0.1, ankle_right: 4.9, foot_in_air: none}
  55.4 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: -0.7, falling_ahead_deg_s: -19.5, falling_left_deg_s: 18.9, turning: -0.526, knee_left: 6, knee_right: -26.8, ankle_left: -0.3, ankle_right: 5.6, foot_in_air: none}
  55.4 s  look() -> {me: [4.94, 0.49, -0.1], seen: 77 % of the map}
  55.4 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: -0.7, falling_ahead_deg_s: -15.6, falling_left_deg_s: 17.8, turning: -0.513, knee_left: 5.9, knee_right: -26.5, ankle_left: 1.3, ankle_right: 6.4, foot_in_air: none}
  55.4 s  where() -> {x: 4.92, y: 0.479, heading: -0.099, seconds: 55.4}
  55.4 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: -0.3, falling_ahead_deg_s: -26.6, falling_left_deg_s: 26.4, turning: -0.568, knee_left: 7.9, knee_right: -26.6, ankle_left: 0.1, ankle_right: 5.5, foot_in_air: none}
  55.4 s  feel() -> {lean_ahead_deg: -1.6, lean_left_deg: 0.3, falling_ahead_deg_s: -20, falling_left_deg_s: 35.5, turning: -0.246, knee_left: 6.3, knee_right: -25.5, ankle_left: 0.7, ankle_right: 5.6, foot_in_air: none}
  55.5 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.5, falling_ahead_deg_s: 3.5, falling_left_deg_s: -5.2, turning: -0.049, knee_left: -11.9, knee_right: -24.4, ankle_left: 18.3, ankle_right: 5.6, foot_in_air: right}
  55.5 s  feel() -> {lean_ahead_deg: -1.6, lean_left_deg: 0.5, falling_ahead_deg_s: 15.2, falling_left_deg_s: -0.2, turning: 0.302, knee_left: -11.2, knee_right: -13.7, ankle_left: 24, ankle_right: 4.7, foot_in_air: right}
  55.5 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 0.4, falling_ahead_deg_s: 15, falling_left_deg_s: -10.2, turning: 0.11, knee_left: -30.3, knee_right: -1, ankle_left: 15.9, ankle_right: 2.6, foot_in_air: right}
  55.5 s  look() -> {me: [4.95, 0.51, -0.13], seen: 77 % of the map}
  55.5 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 0.4, falling_ahead_deg_s: 14, falling_left_deg_s: -11.9, turning: 0.042, knee_left: -32.9, knee_right: -0.3, ankle_left: 15.5, ankle_right: 3.3, foot_in_air: right}
  55.5 s  where() -> {x: 4.96, y: 0.522, heading: -0.129, seconds: 55.5}
  55.5 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: 0.4, falling_ahead_deg_s: 28.7, falling_left_deg_s: 2.1, turning: 0.153, knee_left: -37.1, knee_right: 2.1, ankle_left: 10.3, ankle_right: -0.7, foot_in_air: right}
  55.5 s  feel() -> {lean_ahead_deg: 0, lean_left_deg: 0.5, falling_ahead_deg_s: 34.3, falling_left_deg_s: 13.2, turning: 0.057, knee_left: -36.1, knee_right: 1.1, ankle_left: 3.6, ankle_right: -0.7, foot_in_air: right}
  55.6 s  feel() -> {lean_ahead_deg: 0.8, lean_left_deg: 0.8, falling_ahead_deg_s: 32.8, falling_left_deg_s: 14.4, turning: 0.097, knee_left: -34.3, knee_right: 1.3, ankle_left: 2, ankle_right: 0, foot_in_air: right}
  55.6 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 1, falling_ahead_deg_s: 34.4, falling_left_deg_s: 14, turning: 0.102, knee_left: -32.7, knee_right: 0.3, ankle_left: -1.6, ankle_right: 1.8, foot_in_air: right}
  55.6 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: 1.2, falling_ahead_deg_s: 36.3, falling_left_deg_s: 7.1, turning: 0.076, knee_left: -27.9, knee_right: -0.7, ankle_left: -2.4, ankle_right: 2.2, foot_in_air: right}
  55.6 s  look() -> {me: [5.0, 0.56, -0.13], seen: 78 % of the map}
  55.6 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: 1.2, falling_ahead_deg_s: 40.7, falling_left_deg_s: 8.3, turning: 0.06, knee_left: -27.8, knee_right: -1.4, ankle_left: -2.1, ankle_right: 1.7, foot_in_air: right}
  55.6 s  where() -> {x: 4.97, y: 0.559, heading: -0.114, seconds: 55.6}
  55.6 s  walk(0.22, -0.05, 0)
  55.6 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: 1.3, falling_ahead_deg_s: 31.6, falling_left_deg_s: 5.3, turning: 0.325, knee_left: -21.8, knee_right: -0.2, ankle_left: -1.4, ankle_right: 4, foot_in_air: right}
  55.6 s  feel() -> {lean_ahead_deg: 3.5, lean_left_deg: 1.4, falling_ahead_deg_s: 20.8, falling_left_deg_s: 4.6, turning: 0.409, knee_left: -19.1, knee_right: -2.1, ankle_left: -2.5, ankle_right: 4.6, foot_in_air: right}
  55.7 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: 1.5, falling_ahead_deg_s: 15.9, falling_left_deg_s: 4.8, turning: 0.24, knee_left: -17.9, knee_right: -4.5, ankle_left: -4.9, ankle_right: 7.9, foot_in_air: right}
  55.7 s  feel() -> {lean_ahead_deg: 4.2, lean_left_deg: 1.6, falling_ahead_deg_s: 3.2, falling_left_deg_s: 8.7, turning: 0.126, knee_left: -16.3, knee_right: -2, ankle_left: -4.2, ankle_right: 5.5, foot_in_air: right}
  55.7 s  feel() -> {lean_ahead_deg: 4.4, lean_left_deg: 1.7, falling_ahead_deg_s: 7.3, falling_left_deg_s: 7.6, turning: 0.163, knee_left: -19.1, knee_right: -4.3, ankle_left: -3.9, ankle_right: 3.8, foot_in_air: right}
  55.7 s  look() -> {me: [4.99, 0.57, -0.09], seen: 77 % of the map}
  55.7 s  feel() -> {lean_ahead_deg: 4.4, lean_left_deg: 1.7, falling_ahead_deg_s: 7.2, falling_left_deg_s: 6.1, turning: 0.215, knee_left: -20.6, knee_right: -4.7, ankle_left: -3.7, ankle_right: 4.5, foot_in_air: right}
  55.7 s  where() -> {x: 5, y: 0.544, heading: -0.106, seconds: 55.7}
  55.7 s  feel() -> {lean_ahead_deg: 4.5, lean_left_deg: 1.7, falling_ahead_deg_s: -0.2, falling_left_deg_s: -5.2, turning: 0.166, knee_left: -23.9, knee_right: -4.4, ankle_left: -5.5, ankle_right: 0.6, foot_in_air: right}
  55.7 s  feel() -> {lean_ahead_deg: 4.5, lean_left_deg: 1.5, falling_ahead_deg_s: -7.5, falling_left_deg_s: -5.7, turning: 0.087, knee_left: -27.3, knee_right: -4.2, ankle_left: -8.2, ankle_right: 0.1, foot_in_air: right}
  55.8 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: 1.4, falling_ahead_deg_s: -28.3, falling_left_deg_s: -5.2, turning: 0.003, knee_left: -29.6, knee_right: -2.9, ankle_left: -8.2, ankle_right: -0.8, foot_in_air: right}
  55.8 s  feel() -> {lean_ahead_deg: 3.3, lean_left_deg: 1.4, falling_ahead_deg_s: -41.7, falling_left_deg_s: -0.7, turning: 0.003, knee_left: -31.9, knee_right: -0.9, ankle_left: -9.9, ankle_right: -0.8, foot_in_air: right}
  55.8 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 1.4, falling_ahead_deg_s: -30.6, falling_left_deg_s: 8, turning: 0.146, knee_left: -35.8, knee_right: -1, ankle_left: -11.1, ankle_right: -0.7, foot_in_air: right}
  55.8 s  look() -> {me: [4.98, 0.56, -0.1], seen: 77 % of the map}
  55.8 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 1.4, falling_ahead_deg_s: -29.9, falling_left_deg_s: 6.3, turning: 0.102, knee_left: -35.3, knee_right: -0.5, ankle_left: -10.4, ankle_right: -0.6, foot_in_air: right}
  55.8 s  where() -> {x: 5.01, y: 0.563, heading: -0.076, seconds: 55.8}
  55.8 s  walk(0.22, -0.05, -0.15)
  55.8 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: 1.5, falling_ahead_deg_s: -20.6, falling_left_deg_s: 10.1, turning: 0.228, knee_left: -35.8, knee_right: 0.7, ankle_left: -12.5, ankle_right: -0.6, foot_in_air: right}
  55.8 s  feel() -> {lean_ahead_deg: 1.6, lean_left_deg: 1.6, falling_ahead_deg_s: -36.6, falling_left_deg_s: 2.6, turning: 0.266, knee_left: -36.8, knee_right: 2.1, ankle_left: -12.5, ankle_right: -1.4, foot_in_air: right}
  55.9 s  feel() -> {lean_ahead_deg: 0.8, lean_left_deg: 1.6, falling_ahead_deg_s: -42, falling_left_deg_s: -2.2, turning: 0.047, knee_left: -40, knee_right: 2.2, ankle_left: -12.3, ankle_right: -1.2, foot_in_air: right}
  55.9 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: 1.7, falling_ahead_deg_s: -40.5, falling_left_deg_s: 6.2, turning: -0.189, knee_left: -43.3, knee_right: 2.5, ankle_left: -12.7, ankle_right: 0, foot_in_air: right}
  55.9 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: 1.8, falling_ahead_deg_s: -30.3, falling_left_deg_s: 3.5, turning: -0.21, knee_left: -43.8, knee_right: 4.3, ankle_left: -13.4, ankle_right: 0.5, foot_in_air: right}
  55.9 s  look() -> {me: [5.02, 0.55, -0.09], seen: 80 % of the map}
  55.9 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: 1.8, falling_ahead_deg_s: -28.9, falling_left_deg_s: 3.7, turning: -0.217, knee_left: -44, knee_right: 3.9, ankle_left: -13.1, ankle_right: -0.6, foot_in_air: right}
  55.9 s  where() -> {x: 5.03, y: 0.558, heading: -0.08, seconds: 55.9}
  55.9 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 1.8, falling_ahead_deg_s: -20.9, falling_left_deg_s: -1.3, turning: 0.097, knee_left: -43.4, knee_right: 5, ankle_left: -12.9, ankle_right: 0.3, foot_in_air: none}
  55.9 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: 1.8, falling_ahead_deg_s: -15.6, falling_left_deg_s: -11.3, turning: 0.192, knee_left: -42.3, knee_right: 5.2, ankle_left: -11.7, ankle_right: -0.4, foot_in_air: none}
  56.0 s  feel() -> {lean_ahead_deg: -2.1, lean_left_deg: 1.6, falling_ahead_deg_s: -1.9, falling_left_deg_s: -14.7, turning: 0.288, knee_left: -42.5, knee_right: 6.2, ankle_left: -12.4, ankle_right: 0, foot_in_air: none}
  56.0 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 1.2, falling_ahead_deg_s: 14.7, falling_left_deg_s: -25.3, turning: 0.32, knee_left: -38.8, knee_right: 5.2, ankle_left: -11.2, ankle_right: -0.1, foot_in_air: none}
  56.0 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 0.7, falling_ahead_deg_s: 2.8, falling_left_deg_s: -30.1, turning: 0.5, knee_left: -34.3, knee_right: 6.3, ankle_left: -9.4, ankle_right: -0, foot_in_air: left}
  56.0 s  look() -> {me: [5.04, 0.53, -0.09], seen: 79 % of the map}
  56.0 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 0.7, falling_ahead_deg_s: 4.8, falling_left_deg_s: -31.2, turning: 0.513, knee_left: -35.2, knee_right: 6.8, ankle_left: -9.3, ankle_right: -0.2, foot_in_air: left}
  56.0 s  where() -> {x: 5.06, y: 0.54, heading: -0.074, seconds: 56}
  56.0 s  walk(0.22, 0, -0.15)
  56.0 s  feel() -> {lean_ahead_deg: -2.1, lean_left_deg: 0.1, falling_ahead_deg_s: -3.7, falling_left_deg_s: -36.3, turning: 0.321, knee_left: -29.5, knee_right: 5.7, ankle_left: -7.4, ankle_right: 1.3, foot_in_air: left}
  56.0 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: -0.4, falling_ahead_deg_s: 13.2, falling_left_deg_s: -17.6, turning: 0.429, knee_left: -25.8, knee_right: -0.5, ankle_left: -7.7, ankle_right: 7.1, foot_in_air: left}
  56.1 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: -0.6, falling_ahead_deg_s: 17.5, falling_left_deg_s: -1, turning: 0.047, knee_left: -22.3, knee_right: -6.2, ankle_left: -8, ankle_right: 16, foot_in_air: left}
  56.1 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: -0.7, falling_ahead_deg_s: 18, falling_left_deg_s: 4.9, turning: -0.464, knee_left: -14.4, knee_right: -23.5, ankle_left: -6, ankle_right: 11.5, foot_in_air: left}
  56.1 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: -0.6, falling_ahead_deg_s: 22.8, falling_left_deg_s: 11.4, turning: -0.246, knee_left: -7.4, knee_right: -35.7, ankle_left: -3.3, ankle_right: 4.4, foot_in_air: left}
  56.1 s  look() -> {me: [5.06, 0.5, -0.06], seen: 79 % of the map}
  56.1 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: -0.6, falling_ahead_deg_s: 23.4, falling_left_deg_s: 11.4, turning: -0.24, knee_left: -7.6, knee_right: -36.5, ankle_left: -3, ankle_right: 4.5, foot_in_air: left}
  56.1 s  where() -> {x: 5.08, y: 0.496, heading: -0.052, seconds: 56.1}
  56.1 s  walk(0.22, 0, 0)
  56.1 s  feel() -> {lean_ahead_deg: -0, lean_left_deg: -0.5, falling_ahead_deg_s: 39.9, falling_left_deg_s: 0.3, turning: -0.049, knee_left: -4.1, knee_right: -35.5, ankle_left: -2, ankle_right: 1.7, foot_in_air: left}
  56.1 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: -0.6, falling_ahead_deg_s: 46.5, falling_left_deg_s: -7.4, turning: -0.072, knee_left: -0.2, knee_right: -29.2, ankle_left: -0.3, ankle_right: 0.9, foot_in_air: left}
  56.2 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: -0.7, falling_ahead_deg_s: 58.9, falling_left_deg_s: 2.3, turning: 0.034, knee_left: 0.3, knee_right: -21.9, ankle_left: -1, ankle_right: 1.9, foot_in_air: left}
  56.2 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: -0.5, falling_ahead_deg_s: 15.9, falling_left_deg_s: 10.1, turning: -0.226, knee_left: 1.8, knee_right: -18.8, ankle_left: -0.9, ankle_right: 1.4, foot_in_air: left}
  56.2 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: -0.4, falling_ahead_deg_s: 15.4, falling_left_deg_s: 3.7, turning: -0.267, knee_left: 1.9, knee_right: -18.2, ankle_left: 6.1, ankle_right: 3.1, foot_in_air: left}
  56.2 s  look() -> {me: [5.08, 0.48, -0.08], seen: 79 % of the map}
  56.2 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: -0.4, falling_ahead_deg_s: 16.4, falling_left_deg_s: 3.5, turning: -0.227, knee_left: 1.2, knee_right: -17.3, ankle_left: 6.3, ankle_right: 3.3, foot_in_air: left}
```
