# Ground 13: code error

After 53 s: 77 % of the way done, 1.6 m left. No rock, hole or loose stone was touched in the last two seconds. Most lean 7 deg. Error: my code computed too long without moving

```
   0.0 s  look() -> {me: [0.02, -0.0, 0.01], seen: 75 % of the map}
   0.0 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: -0.1, falling_ahead_deg_s: -3.9, falling_left_deg_s: -2.5, turning: -0.087, knee_left: -16.8, knee_right: -2.8, ankle_left: 0.9, ankle_right: 9.5, foot_in_air: none}
   0.0 s  NOTE eyes: I see the orange pole, too far to measure
   0.0 s  arms(left=[0.2, 0.35, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.35, 0.0, 0.3, 0.0, 0.0, 0.0])
   0.0 s  hands(0.5, 0.5)
   0.0 s  where() -> {x: 0.014, y: 0.018, heading: 0.008, seconds: 0}
   0.0 s  steps(lift=0.12, period=1.1, crouch=0)
   0.5 s  feel() -> {lean_ahead_deg: 3.6, lean_left_deg: 0.2, falling_ahead_deg_s: -9.9, falling_left_deg_s: 2.3, turning: 0.056, knee_left: -14.2, knee_right: -1.6, ankle_left: 1.7, ankle_right: 11.4, foot_in_air: none}
   0.5 s  look() -> {me: [-0.01, 0.02, 0.0], seen: 75 % of the map}
   0.5 s  where() -> {x: -0.014, y: 0.039, heading: 0.015, seconds: 0.5}
   1.0 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 0.3, falling_ahead_deg_s: -2.9, falling_left_deg_s: -0.5, turning: 0.003, knee_left: -15.7, knee_right: 0.5, ankle_left: 0.8, ankle_right: 13.3, foot_in_air: none}
   1.0 s  look() -> {me: [0.03, 0.01, 0.02], seen: 75 % of the map}
   1.0 s  where() -> {x: 0, y: 0.034, heading: 0.004, seconds: 1}
   1.0 s  NOTE legs: first careful steps
   1.0 s  foot_height(0, 0)
   1.0 s  walk(0.15, 0, -0.15)
   1.3 s  walk(0.15, -0.05, -0.15)
   1.5 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: 0.8, falling_ahead_deg_s: -16.9, falling_left_deg_s: -5.7, turning: -0.117, knee_left: -14, knee_right: -5.9, ankle_left: 9.9, ankle_right: 14.8, foot_in_air: left}
   1.5 s  look() -> {me: [-0.0, 0.04, -0.02], seen: 75 % of the map}
   1.5 s  where() -> {x: 0.027, y: 0.014, heading: -0.014, seconds: 1.5}
   1.5 s  walk(0.15, 0, -0.15)
   1.6 s  walk(0.15, -0.05, -0.15)
   1.7 s  walk(0.15, 0, -0.15)
   1.8 s  walk(0.15, -0.05, -0.15)
   1.9 s  NOTE Arms out: catching my balance
   ... 467 lines left out ...
  44.6 s  walk(0.25, 0, 0)
  44.7 s  foot_height(0.017, 0)
  44.8 s  walk(0.25, 0, 0.15)
  44.9 s  foot_height(0, 0)
  45.0 s  feel() -> {lean_ahead_deg: -2.4, lean_left_deg: 1.2, falling_ahead_deg_s: 1.8, falling_left_deg_s: -9.3, turning: 0.299, knee_left: -42.8, knee_right: 4.4, ankle_left: -10, ankle_right: 0.5, foot_in_air: none}
  45.0 s  look() -> {me: [4.23, -0.73, 0.11], seen: 79 % of the map}
  45.0 s  where() -> {x: 4.21, y: -0.721, heading: 0.101, seconds: 45}
  45.1 s  foot_height(0, 0.02)
  45.1 s  walk(0.15, 0, 0.15)
  45.2 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  45.2 s  foot_height(0, 0)
  45.2 s  walk(0.25, 0, 0.15)
  45.3 s  NOTE Arms out: catching my balance
  45.3 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  45.3 s  walk(0.25, 0, 0.3)
  45.4 s  foot_height(0, 0.017)
  45.5 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: -0.7, falling_ahead_deg_s: -11.4, falling_left_deg_s: 3.7, turning: 0.032, knee_left: 3.6, knee_right: -36, ankle_left: -0.1, ankle_right: -0, foot_in_air: left}
  45.5 s  look() -> {me: [4.27, -0.79, 0.12], seen: 80 % of the map}
  45.5 s  where() -> {x: 4.27, y: -0.796, heading: 0.132, seconds: 45.5}
  45.5 s  foot_height(0.018, 0)
  45.5 s  walk(0.25, 0, 0.15)
  45.7 s  foot_height(0, 0)
  46.0 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: 2.1, falling_ahead_deg_s: -30.3, falling_left_deg_s: 2.7, turning: 0.081, knee_left: -33.7, knee_right: 0.1, ankle_left: -11, ankle_right: 0.5, foot_in_air: right}
  46.0 s  look() -> {me: [4.36, -0.76, 0.24], seen: 81 % of the map}
  46.0 s  where() -> {x: 4.34, y: -0.75, heading: 0.248, seconds: 46}
  46.3 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  46.4 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  46.5 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: -1.2, falling_ahead_deg_s: -25.2, falling_left_deg_s: 2.9, turning: 0.155, knee_left: -3.5, knee_right: -20.8, ankle_left: -1.2, ankle_right: 6.9, foot_in_air: left}
  46.5 s  look() -> {me: [4.48, -0.82, 0.34], seen: 80 % of the map}
  46.5 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  46.5 s  where() -> {x: 4.49, y: -0.823, heading: 0.331, seconds: 46.5}
  46.6 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  46.7 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  46.8 s  arms(left=[0.2, 0.52, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.52, 0.0, 0.3, 0.0, 0.0, 0.0])
  46.9 s  arms(left=[0.2, 0.49, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.49, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.0 s  feel() -> {lean_ahead_deg: 3.5, lean_left_deg: 1.6, falling_ahead_deg_s: -29.3, falling_left_deg_s: 0.8, turning: 0.253, knee_left: -24.5, knee_right: -2.3, ankle_left: -3.6, ankle_right: -0.6, foot_in_air: right}
  47.0 s  look() -> {me: [4.55, -0.7, 0.42], seen: 77 % of the map}
  47.0 s  arms(left=[0.2, 0.46, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.46, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.0 s  where() -> {x: 4.56, y: -0.718, heading: 0.436, seconds: 47}
  47.1 s  arms(left=[0.2, 0.43, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.43, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.1 s  walk(0.25, 0, 0)
  47.2 s  arms(left=[0.2, 0.4, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.4, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.3 s  arms(left=[0.2, 0.37, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.37, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.3 s  walk(0.22, 0.1, 0)
  47.4 s  arms(left=[0.2, 0.35, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.35, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.4 s  walk(0.22, 0.05, 0)
  47.5 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: -0.9, falling_ahead_deg_s: -16.3, falling_left_deg_s: 6.7, turning: -0.026, knee_left: -1.4, knee_right: -21.4, ankle_left: 3.5, ankle_right: -1.3, foot_in_air: left}
  47.5 s  look() -> {me: [4.71, -0.77, 0.51], seen: 75 % of the map}
  47.5 s  where() -> {x: 4.71, y: -0.765, heading: 0.487, seconds: 47.5}
  47.5 s  walk(0.22, 0.05, 0.15)
  47.8 s  NOTE Arms out: catching my balance
  47.8 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  47.8 s  walk(0.25, 0, 0.15)
  47.9 s  walk(0.25, 0, 0)
  48.0 s  feel() -> {lean_ahead_deg: 5.3, lean_left_deg: 2.1, falling_ahead_deg_s: 10.4, falling_left_deg_s: 13.4, turning: 0.167, knee_left: -30, knee_right: 1.9, ankle_left: -6.3, ankle_right: 2.4, foot_in_air: right}
  48.0 s  look() -> {me: [4.78, -0.59, 0.52], seen: 75 % of the map}
  48.0 s  where() -> {x: 4.77, y: -0.604, heading: 0.506, seconds: 48}
  48.5 s  feel() -> {lean_ahead_deg: 4.2, lean_left_deg: 0.3, falling_ahead_deg_s: 14.5, falling_left_deg_s: -8.6, turning: -0.222, knee_left: 0.4, knee_right: -14.9, ankle_left: 12.1, ankle_right: 18.6, foot_in_air: left}
  48.5 s  look() -> {me: [4.91, -0.57, 0.59], seen: 73 % of the map}
  48.5 s  where() -> {x: 4.91, y: -0.585, heading: 0.573, seconds: 48.5}
  48.5 s  walk(0.25, 0, 0.15)
  48.6 s  walk(0.22, 0.05, 0)
  48.8 s  walk(0.22, 0, 0)
  49.0 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: 1.1, falling_ahead_deg_s: 28.7, falling_left_deg_s: 21.2, turning: 0.246, knee_left: -40.1, knee_right: 1.3, ankle_left: 0.6, ankle_right: 1.9, foot_in_air: right}
  49.0 s  look() -> {me: [4.95, -0.46, 0.51], seen: 74 % of the map}
  49.0 s  where() -> {x: 4.96, y: -0.478, heading: 0.505, seconds: 49}
  49.1 s  walk(0.22, 0, -0.15)
  49.4 s  walk(0.22, 0, 0)
  49.5 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 0.7, falling_ahead_deg_s: 39.1, falling_left_deg_s: 0.7, turning: -0.141, knee_left: 1.1, knee_right: -19.3, ankle_left: -0, ankle_right: 29.2, foot_in_air: left}
  49.5 s  look() -> {me: [5.06, -0.45, 0.52], seen: 75 % of the map}
  49.5 s  where() -> {x: 5.03, y: -0.444, heading: 0.535, seconds: 49.5}
  49.7 s  walk(0.22, 0.05, 0)
  49.8 s  walk(0.25, 0, 0)
  50.0 s  feel() -> {lean_ahead_deg: -2.4, lean_left_deg: -0.6, falling_ahead_deg_s: 13.9, falling_left_deg_s: 12, turning: 0.137, knee_left: -1.1, knee_right: -24.5, ankle_left: 12.2, ankle_right: -5, foot_in_air: right}
  50.0 s  look() -> {me: [4.99, -0.44, 0.48], seen: 74 % of the map}
  50.0 s  where() -> {x: 5.02, y: -0.446, heading: 0.485, seconds: 50}
  50.5 s  feel() -> {lean_ahead_deg: -3.5, lean_left_deg: 1.4, falling_ahead_deg_s: 17, falling_left_deg_s: -13.5, turning: -0.134, knee_left: -20.7, knee_right: -11.6, ankle_left: -6.4, ankle_right: 12.8, foot_in_air: none}
  50.5 s  look() -> {me: [5.0, -0.46, 0.51], seen: 75 % of the map}
  50.5 s  where() -> {x: 4.99, y: -0.478, heading: 0.509, seconds: 50.5}
  50.7 s  walk(0.22, 0.05, 0)
  50.8 s  walk(0.25, 0, 0)
  51.0 s  feel() -> {lean_ahead_deg: -2.9, lean_left_deg: 0.4, falling_ahead_deg_s: -28.2, falling_left_deg_s: 0.4, turning: 0.232, knee_left: 0.9, knee_right: -41.2, ankle_left: -0.8, ankle_right: -14.1, foot_in_air: left}
  51.0 s  look() -> {me: [5.0, -0.46, 0.49], seen: 74 % of the map}
  51.0 s  where() -> {x: 4.99, y: -0.462, heading: 0.484, seconds: 51}
  51.3 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: 0.6, falling_ahead_deg_s: 33, falling_left_deg_s: 9.6, turning: 0.157, knee_left: -29, knee_right: 3.4, ankle_left: -10, ankle_right: 9.1, foot_in_air: right}
  51.3 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0.7, falling_ahead_deg_s: 5.9, falling_left_deg_s: 1.7, turning: 0.078, knee_left: -28.3, knee_right: 3.8, ankle_left: -10.8, ankle_right: 10.2, foot_in_air: right}
  51.3 s  feel() -> {lean_ahead_deg: 3.5, lean_left_deg: 0.6, falling_ahead_deg_s: -5.4, falling_left_deg_s: -4.1, turning: 0.019, knee_left: -26.5, knee_right: 3.3, ankle_left: -9.3, ankle_right: 7.4, foot_in_air: right}
  51.3 s  look() -> {me: [4.98, -0.4, 0.47], seen: 73 % of the map}
  51.3 s  feel() -> {lean_ahead_deg: 3.5, lean_left_deg: 0.6, falling_ahead_deg_s: -4.4, falling_left_deg_s: -3, turning: -0.009, knee_left: -27, knee_right: 3.9, ankle_left: -10, ankle_right: 6.7, foot_in_air: right}
  51.3 s  where() -> {x: 4.97, y: -0.384, heading: 0.47, seconds: 51.3}
  51.3 s  walk(0.25, 0, -0.15)
  51.3 s  feel() -> {lean_ahead_deg: 3.6, lean_left_deg: 0.7, falling_ahead_deg_s: 5.1, falling_left_deg_s: 6.6, turning: 0.018, knee_left: -26.7, knee_right: 0.7, ankle_left: -10.4, ankle_right: 9.7, foot_in_air: right}
  51.3 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0.8, falling_ahead_deg_s: -15.7, falling_left_deg_s: 10.6, turning: 0.113, knee_left: -28.9, knee_right: 1.2, ankle_left: -10.3, ankle_right: 9.1, foot_in_air: right}
  51.4 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: 1, falling_ahead_deg_s: -32.5, falling_left_deg_s: 10.6, turning: 0.146, knee_left: -31.2, knee_right: -0, ankle_left: -12.2, ankle_right: 6, foot_in_air: right}
  51.4 s  feel() -> {lean_ahead_deg: 2.4, lean_left_deg: 1.1, falling_ahead_deg_s: -21.5, falling_left_deg_s: 6.1, turning: 0.193, knee_left: -31.6, knee_right: -0.9, ankle_left: -12.1, ankle_right: 2.2, foot_in_air: right}
  51.4 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: 1.2, falling_ahead_deg_s: -16.8, falling_left_deg_s: 8.5, turning: 0.067, knee_left: -29.8, knee_right: -1.3, ankle_left: -11.8, ankle_right: -0.2, foot_in_air: right}
  51.4 s  look() -> {me: [5.0, -0.38, 0.48], seen: 73 % of the map}
  51.4 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: 1.2, falling_ahead_deg_s: -15, falling_left_deg_s: 3.7, turning: 0.042, knee_left: -29.8, knee_right: -2.9, ankle_left: -11, ankle_right: -0.5, foot_in_air: right}
  51.4 s  where() -> {x: 5.01, y: -0.386, heading: 0.483, seconds: 51.4}
  51.4 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: 1.2, falling_ahead_deg_s: -21.7, falling_left_deg_s: -3.1, turning: 0.185, knee_left: -30.2, knee_right: -1.5, ankle_left: -8.1, ankle_right: -1, foot_in_air: right}
  51.4 s  feel() -> {lean_ahead_deg: 1.2, lean_left_deg: 1.1, falling_ahead_deg_s: -25.4, falling_left_deg_s: -5.1, turning: 0.209, knee_left: -30.5, knee_right: -0.1, ankle_left: -7.8, ankle_right: 0.3, foot_in_air: right}
  51.5 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: 1, falling_ahead_deg_s: -49.8, falling_left_deg_s: -5.1, turning: 0.026, knee_left: -30.8, knee_right: 0.8, ankle_left: -3.8, ankle_right: 0, foot_in_air: right}
  51.5 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: 1, falling_ahead_deg_s: -51.8, falling_left_deg_s: 0.7, turning: -0.296, knee_left: -32.4, knee_right: 1.8, ankle_left: -3.5, ankle_right: -0.4, foot_in_air: right}
  51.5 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 1.1, falling_ahead_deg_s: -20.7, falling_left_deg_s: 6.7, turning: -0.245, knee_left: -32.8, knee_right: 3.7, ankle_left: -2.5, ankle_right: -1, foot_in_air: right}
  51.5 s  look() -> {me: [5.04, -0.38, 0.49], seen: 76 % of the map}
  51.5 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 1.1, falling_ahead_deg_s: -21.5, falling_left_deg_s: 7.5, turning: -0.238, knee_left: -31.9, knee_right: 3.6, ankle_left: -2.2, ankle_right: 0.2, foot_in_air: right}
  51.5 s  where() -> {x: 5.06, y: -0.362, heading: 0.462, seconds: 51.5}
  51.5 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 1.2, falling_ahead_deg_s: -9.4, falling_left_deg_s: -0.4, turning: -0.094, knee_left: -31.4, knee_right: 3.1, ankle_left: -0.3, ankle_right: -0.5, foot_in_air: none}
  51.5 s  feel() -> {lean_ahead_deg: -2.1, lean_left_deg: 1.2, falling_ahead_deg_s: -7.8, falling_left_deg_s: -6.2, turning: -0.008, knee_left: -33.5, knee_right: 4.8, ankle_left: 0.4, ankle_right: -0.1, foot_in_air: none}
  51.6 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 1.2, falling_ahead_deg_s: 16.1, falling_left_deg_s: -7.7, turning: 0.133, knee_left: -32.1, knee_right: 6, ankle_left: 2, ankle_right: 0.4, foot_in_air: none}
  51.6 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: 0.9, falling_ahead_deg_s: 3.6, falling_left_deg_s: -18.6, turning: 0.212, knee_left: -29.2, knee_right: 7, ankle_left: 2.9, ankle_right: 0.2, foot_in_air: none}
  51.6 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 0.5, falling_ahead_deg_s: 0.2, falling_left_deg_s: -29.4, turning: 0.207, knee_left: -26.3, knee_right: 7.7, ankle_left: 5, ankle_right: 0.3, foot_in_air: left}
  51.6 s  look() -> {me: [5.07, -0.38, 0.5], seen: 75 % of the map}
  51.6 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: 0.5, falling_ahead_deg_s: -0.7, falling_left_deg_s: -29.5, turning: 0.201, knee_left: -26, knee_right: 6, ankle_left: 4.8, ankle_right: 0.6, foot_in_air: left}
  51.6 s  where() -> {x: 5.08, y: -0.376, heading: 0.479, seconds: 51.6}
  51.6 s  feel() -> {lean_ahead_deg: -2.1, lean_left_deg: 0.2, falling_ahead_deg_s: 4.2, falling_left_deg_s: -7.3, turning: 0.142, knee_left: -23, knee_right: -4.2, ankle_left: 5.5, ankle_right: 12.9, foot_in_air: left}
  51.6 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: 0.1, falling_ahead_deg_s: 13.5, falling_left_deg_s: -0.8, turning: -0.221, knee_left: -17.5, knee_right: 0, ankle_left: 5.9, ankle_right: 20.3, foot_in_air: left}
  51.7 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 0, falling_ahead_deg_s: 24.7, falling_left_deg_s: -8.1, turning: -0.349, knee_left: -12.7, knee_right: -0.1, ankle_left: 5.3, ankle_right: 23.7, foot_in_air: left}
  51.7 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: -0.4, falling_ahead_deg_s: 31.6, falling_left_deg_s: -21.1, turning: -0.559, knee_left: -4.5, knee_right: -11.7, ankle_left: 4, ankle_right: 20.1, foot_in_air: left}
  51.7 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: -0.5, falling_ahead_deg_s: 18.2, falling_left_deg_s: 6.8, turning: 0.036, knee_left: 0.1, knee_right: -21.3, ankle_left: 3.7, ankle_right: 14.7, foot_in_air: left}
  51.7 s  look() -> {me: [5.12, -0.41, 0.48], seen: 75 % of the map}
  51.7 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: -0.5, falling_ahead_deg_s: 16.9, falling_left_deg_s: 9.1, turning: -0.019, knee_left: 0.6, knee_right: -20.8, ankle_left: 3.1, ankle_right: 13.4, foot_in_air: left}
  51.7 s  where() -> {x: 5.1, y: -0.387, heading: 0.472, seconds: 51.7}
  51.7 s  walk(0.22, 0.05, -0.15)
  51.7 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: -0.5, falling_ahead_deg_s: 44.3, falling_left_deg_s: -7.3, turning: 0.227, knee_left: 0.5, knee_right: -24.6, ankle_left: 5.1, ankle_right: 8.7, foot_in_air: left}
  51.7 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: -0.7, falling_ahead_deg_s: 36.7, falling_left_deg_s: -13.6, turning: -0.039, knee_left: 0.6, knee_right: -21.5, ankle_left: 7, ankle_right: 4.7, foot_in_air: left}
  51.8 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: -0.9, falling_ahead_deg_s: 47.1, falling_left_deg_s: -9, turning: -0.104, knee_left: -0.5, knee_right: -18.4, ankle_left: 9.7, ankle_right: 3.5, foot_in_air: left}
  51.8 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.9, falling_ahead_deg_s: 27.2, falling_left_deg_s: -0.6, turning: -0.222, knee_left: -0.1, knee_right: -16, ankle_left: 11.1, ankle_right: 1.7, foot_in_air: left}
  51.8 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: -1, falling_ahead_deg_s: 14.6, falling_left_deg_s: -5.2, turning: -0.202, knee_left: -0.5, knee_right: -11.8, ankle_left: 11.3, ankle_right: 3.9, foot_in_air: left}
  51.8 s  look() -> {me: [5.13, -0.41, 0.47], seen: 75 % of the map}
  51.8 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: -1, falling_ahead_deg_s: 14.2, falling_left_deg_s: -6.3, turning: -0.125, knee_left: 0.6, knee_right: -12.5, ankle_left: 11.6, ankle_right: 3.3, foot_in_air: left}
  51.8 s  where() -> {x: 5.13, y: -0.401, heading: 0.471, seconds: 51.8}
  51.8 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: -1, falling_ahead_deg_s: 9.1, falling_left_deg_s: -0.8, turning: -0.022, knee_left: -0.6, knee_right: -12.5, ankle_left: 13.4, ankle_right: 1.4, foot_in_air: left}
  51.8 s  feel() -> {lean_ahead_deg: 3.6, lean_left_deg: -1, falling_ahead_deg_s: -11.8, falling_left_deg_s: -3.8, turning: -0.256, knee_left: -1.3, knee_right: -18.2, ankle_left: 13.9, ankle_right: 0.6, foot_in_air: left}
  51.9 s  feel() -> {lean_ahead_deg: 3.3, lean_left_deg: -1, falling_ahead_deg_s: -22.6, falling_left_deg_s: -0.9, turning: -0.325, knee_left: -1, knee_right: -21.8, ankle_left: 13, ankle_right: -1.6, foot_in_air: left}
  51.9 s  feel() -> {lean_ahead_deg: 2.8, lean_left_deg: -0.9, falling_ahead_deg_s: -26, falling_left_deg_s: 5.8, turning: -0.317, knee_left: -0.5, knee_right: -21.9, ankle_left: 10.2, ankle_right: -2.3, foot_in_air: left}
  51.9 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: -0.8, falling_ahead_deg_s: -43.6, falling_left_deg_s: 0.5, turning: -0.269, knee_left: -5.4, knee_right: -24.1, ankle_left: 7.8, ankle_right: -4.5, foot_in_air: left}
  51.9 s  look() -> {me: [5.16, -0.4, 0.45], seen: 76 % of the map}
  51.9 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: -0.8, falling_ahead_deg_s: -45.3, falling_left_deg_s: 1.6, turning: -0.237, knee_left: -5.1, knee_right: -23.5, ankle_left: 7.4, ankle_right: -4.3, foot_in_air: left}
  51.9 s  where() -> {x: 5.15, y: -0.42, heading: 0.44, seconds: 51.9}
  51.9 s  walk(0.22, 0.1, -0.15)
  51.9 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: -0.7, falling_ahead_deg_s: -33, falling_left_deg_s: 0.5, turning: -0.222, knee_left: -6, knee_right: -26, ankle_left: 1.9, ankle_right: -3.3, foot_in_air: left}
  51.9 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: -0.7, falling_ahead_deg_s: -29, falling_left_deg_s: 6, turning: -0.054, knee_left: -2.3, knee_right: -27.9, ankle_left: -0.8, ankle_right: -2.8, foot_in_air: left}
  52.0 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: -0.6, falling_ahead_deg_s: -21.8, falling_left_deg_s: -0.8, turning: -0.213, knee_left: -0.2, knee_right: -32, ankle_left: -1.1, ankle_right: -4, foot_in_air: left}
  52.0 s  feel() -> {lean_ahead_deg: 0, lean_left_deg: -0.7, falling_ahead_deg_s: -15.3, falling_left_deg_s: -0.8, turning: -0.063, knee_left: -0.1, knee_right: -34, ankle_left: 0.4, ankle_right: -4.8, foot_in_air: left}
  52.0 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: -0.7, falling_ahead_deg_s: -2.6, falling_left_deg_s: -4.7, turning: -0.294, knee_left: 1.1, knee_right: -35.6, ankle_left: -0.2, ankle_right: -3.6, foot_in_air: left}
  52.0 s  look() -> {me: [5.16, -0.39, 0.45], seen: 76 % of the map}
  52.0 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: -0.7, falling_ahead_deg_s: -4.7, falling_left_deg_s: -6.7, turning: -0.331, knee_left: 0.3, knee_right: -35.4, ankle_left: 0.5, ankle_right: -4.3, foot_in_air: left}
  52.0 s  where() -> {x: 5.16, y: -0.419, heading: 0.432, seconds: 52}
  52.0 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: -0.8, falling_ahead_deg_s: -4.2, falling_left_deg_s: 1.2, turning: -0.268, knee_left: 2.1, knee_right: -38.3, ankle_left: 0.6, ankle_right: -4.2, foot_in_air: left}
  52.0 s  feel() -> {lean_ahead_deg: -0.4, lean_left_deg: -0.8, falling_ahead_deg_s: -16.7, falling_left_deg_s: -4.7, turning: -0.186, knee_left: 3, knee_right: -38.4, ankle_left: 0.9, ankle_right: -3.7, foot_in_air: left}
  52.1 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: -1, falling_ahead_deg_s: -15.1, falling_left_deg_s: -3.2, turning: -0.301, knee_left: 2.6, knee_right: -38.1, ankle_left: -0.5, ankle_right: -3.8, foot_in_air: left}
  52.1 s  feel() -> {lean_ahead_deg: -1.1, lean_left_deg: -1, falling_ahead_deg_s: -10.6, falling_left_deg_s: -1.1, turning: -0.401, knee_left: 5.2, knee_right: -38.4, ankle_left: -0.6, ankle_right: -2.7, foot_in_air: none}
  52.1 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: -1.2, falling_ahead_deg_s: -13.3, falling_left_deg_s: -6.7, turning: -0.562, knee_left: 5.2, knee_right: -39.5, ankle_left: 0.3, ankle_right: -2.1, foot_in_air: none}
  52.1 s  look() -> {me: [5.18, -0.39, 0.42], seen: 76 % of the map}
  52.1 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: -1.2, falling_ahead_deg_s: -12.5, falling_left_deg_s: -7.1, turning: -0.573, knee_left: 6, knee_right: -38.2, ankle_left: -0.1, ankle_right: -2.5, foot_in_air: none}
  52.1 s  where() -> {x: 5.17, y: -0.397, heading: 0.39, seconds: 52.1}
  52.1 s  walk(0.22, 0.05, -0.15)
  52.1 s  feel() -> {lean_ahead_deg: -1.6, lean_left_deg: -1.4, falling_ahead_deg_s: 2.4, falling_left_deg_s: -4.1, turning: -0.559, knee_left: 6, knee_right: -37.5, ankle_left: 0, ankle_right: -1.3, foot_in_air: none}
  52.1 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: -1.5, falling_ahead_deg_s: 0.8, falling_left_deg_s: 6.2, turning: -0.496, knee_left: 6.6, knee_right: -34.5, ankle_left: 0.4, ankle_right: -1.2, foot_in_air: none}
  52.2 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: -1.3, falling_ahead_deg_s: -3.9, falling_left_deg_s: 16.3, turning: -0.545, knee_left: 6.5, knee_right: -34.8, ankle_left: -0, ankle_right: -0.8, foot_in_air: right}
  52.2 s  feel() -> {lean_ahead_deg: -1.9, lean_left_deg: -0.9, falling_ahead_deg_s: -3.4, falling_left_deg_s: 24.6, turning: -0.181, knee_left: 4.7, knee_right: -31, ankle_left: -0.4, ankle_right: -1.6, foot_in_air: right}
  52.2 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: -0.4, falling_ahead_deg_s: 16.8, falling_left_deg_s: 27.7, turning: 0.138, knee_left: 3.2, knee_right: -28, ankle_left: 0.1, ankle_right: -0.5, foot_in_air: right}
  52.2 s  look() -> {me: [5.2, -0.36, 0.37], seen: 76 % of the map}
  52.2 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: -0.4, falling_ahead_deg_s: 19, falling_left_deg_s: 27.9, turning: 0.103, knee_left: 4.2, knee_right: -28.3, ankle_left: 0.2, ankle_right: -1.2, foot_in_air: right}
  52.2 s  where() -> {x: 5.19, y: -0.367, heading: 0.363, seconds: 52.2}
  52.2 s  feel() -> {lean_ahead_deg: -1.1, lean_left_deg: 0.3, falling_ahead_deg_s: 28, falling_left_deg_s: 28.2, turning: 0.007, knee_left: -0.7, knee_right: -27.7, ankle_left: 4.5, ankle_right: -0.6, foot_in_air: right}
  52.2 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 0.7, falling_ahead_deg_s: 35, falling_left_deg_s: 4.5, turning: -0.092, knee_left: -15, knee_right: -22.6, ankle_left: 2.5, ankle_right: 1, foot_in_air: right}
  52.3 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: 0.7, falling_ahead_deg_s: 29.9, falling_left_deg_s: -1.2, turning: -0.251, knee_left: -30.5, knee_right: -11.1, ankle_left: -3, ankle_right: 2.5, foot_in_air: right}
  52.3 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: 0.6, falling_ahead_deg_s: 33.2, falling_left_deg_s: -8.5, turning: -0.262, knee_left: -32.7, knee_right: -0.5, ankle_left: -4.7, ankle_right: 3.5, foot_in_air: right}
  52.3 s  feel() -> {lean_ahead_deg: 1.6, lean_left_deg: 0.4, falling_ahead_deg_s: 32.8, falling_left_deg_s: -7.1, turning: 0.067, knee_left: -32.8, knee_right: 2.1, ankle_left: -4.7, ankle_right: 5, foot_in_air: right}
  52.3 s  look() -> {me: [5.18, -0.32, 0.35], seen: 77 % of the map}
  52.3 s  feel() -> {lean_ahead_deg: 1.6, lean_left_deg: 0.4, falling_ahead_deg_s: 29.3, falling_left_deg_s: -5.8, turning: 0.062, knee_left: -31.3, knee_right: 2.8, ankle_left: -5.4, ankle_right: 4.8, foot_in_air: right}
  52.3 s  where() -> {x: 5.19, y: -0.298, heading: 0.346, seconds: 52.3}
  52.3 s  walk(0.25, 0, -0.15)
  52.3 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: 0.4, falling_ahead_deg_s: 15.7, falling_left_deg_s: 2, turning: 0.225, knee_left: -27.2, knee_right: 2.8, ankle_left: -6.4, ankle_right: 7.3, foot_in_air: right}
  52.3 s  feel() -> {lean_ahead_deg: 2.5, lean_left_deg: 0.5, falling_ahead_deg_s: 19.8, falling_left_deg_s: 11.1, turning: 0.168, knee_left: -27.1, knee_right: 1.6, ankle_left: -7.1, ankle_right: 7, foot_in_air: right}
  52.4 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: 0.8, falling_ahead_deg_s: 25.2, falling_left_deg_s: 13.5, turning: 0.119, knee_left: -27.5, knee_right: 2.5, ankle_left: -8.6, ankle_right: 9.5, foot_in_air: right}
  52.4 s  feel() -> {lean_ahead_deg: 3.2, lean_left_deg: 1, falling_ahead_deg_s: -0.9, falling_left_deg_s: 10.2, turning: 0.058, knee_left: -27.5, knee_right: 1.1, ankle_left: -8.3, ankle_right: 8.1, foot_in_air: right}
  52.4 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: 1.1, falling_ahead_deg_s: -8.7, falling_left_deg_s: 4.2, turning: 0.047, knee_left: -26.6, knee_right: -0.7, ankle_left: -9.1, ankle_right: 6, foot_in_air: right}
  52.4 s  look() -> {me: [5.17, -0.28, 0.38], seen: 78 % of the map}
  52.4 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: 1.1, falling_ahead_deg_s: -9.5, falling_left_deg_s: 5.9, turning: 0.05, knee_left: -27.1, knee_right: -1.4, ankle_left: -8.6, ankle_right: 6.2, foot_in_air: right}
  52.4 s  where() -> {x: 5.2, y: -0.298, heading: 0.368, seconds: 52.4}
  52.4 s  feel() -> {lean_ahead_deg: 3, lean_left_deg: 1.1, falling_ahead_deg_s: -5, falling_left_deg_s: 3, turning: 0.085, knee_left: -29.7, knee_right: -2.3, ankle_left: -9.2, ankle_right: 4.2, foot_in_air: right}
  52.4 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: 1.2, falling_ahead_deg_s: -8.4, falling_left_deg_s: 4.3, turning: 0.224, knee_left: -30.5, knee_right: -3.2, ankle_left: -10.2, ankle_right: 2.9, foot_in_air: right}
  52.5 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 1.3, falling_ahead_deg_s: -7.7, falling_left_deg_s: 7.8, turning: 0.059, knee_left: -31.9, knee_right: -4.4, ankle_left: -9.8, ankle_right: 0.2, foot_in_air: right}
  52.5 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: 1.3, falling_ahead_deg_s: -28, falling_left_deg_s: -2.4, turning: -0.281, knee_left: -29.4, knee_right: -4.1, ankle_left: -8.8, ankle_right: -0.5, foot_in_air: right}
  52.5 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: 1.5, falling_ahead_deg_s: -18.8, falling_left_deg_s: 8.2, turning: -0.051, knee_left: -26.4, knee_right: -1.4, ankle_left: -6.8, ankle_right: -1, foot_in_air: right}
  52.5 s  look() -> {me: [5.19, -0.28, 0.35], seen: 78 % of the map}
  52.5 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: 1.5, falling_ahead_deg_s: -18.2, falling_left_deg_s: 6.5, turning: -0.078, knee_left: -26.2, knee_right: -1.8, ankle_left: -7.3, ankle_right: -0.2, foot_in_air: right}
  52.5 s  where() -> {x: 5.21, y: -0.272, heading: 0.367, seconds: 52.5}
  52.5 s  feel() -> {lean_ahead_deg: 1.6, lean_left_deg: 1.7, falling_ahead_deg_s: -14.8, falling_left_deg_s: 10.7, turning: 0.089, knee_left: -26.8, knee_right: -0, ankle_left: -5.1, ankle_right: -0.2, foot_in_air: right}
  52.5 s  feel() -> {lean_ahead_deg: 1.1, lean_left_deg: 1.7, falling_ahead_deg_s: -29.8, falling_left_deg_s: -5.8, turning: -0.2, knee_left: -29.9, knee_right: 0.1, ankle_left: -6, ankle_right: -0.4, foot_in_air: right}
  52.6 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: 1.6, falling_ahead_deg_s: -39.3, falling_left_deg_s: -2.1, turning: -0.213, knee_left: -34.6, knee_right: 0.9, ankle_left: -5.7, ankle_right: -0.7, foot_in_air: right}
  52.6 s  feel() -> {lean_ahead_deg: -0.4, lean_left_deg: 1.6, falling_ahead_deg_s: -33.6, falling_left_deg_s: -0.6, turning: -0.482, knee_left: -36.7, knee_right: 2.1, ankle_left: -5.7, ankle_right: -0.2, foot_in_air: right}
  52.6 s  feel() -> {lean_ahead_deg: -1, lean_left_deg: 1.6, falling_ahead_deg_s: -16.3, falling_left_deg_s: -3.4, turning: -0.283, knee_left: -37.7, knee_right: 3.3, ankle_left: -5.2, ankle_right: -0.3, foot_in_air: right}
  52.6 s  look() -> {me: [5.25, -0.27, 0.34], seen: 78 % of the map}
  52.6 s  feel() -> {lean_ahead_deg: -1, lean_left_deg: 1.6, falling_ahead_deg_s: -17.6, falling_left_deg_s: -3.1, turning: -0.237, knee_left: -38.1, knee_right: 3.6, ankle_left: -5.2, ankle_right: 0.4, foot_in_air: right}
  52.6 s  where() -> {x: 5.23, y: -0.251, heading: 0.344, seconds: 52.6}
  52.6 s  walk(0.25, 0, -0.3)
  52.6 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: 1.5, falling_ahead_deg_s: -10.9, falling_left_deg_s: -8.1, turning: -0.037, knee_left: -35.7, knee_right: 4.2, ankle_left: -0.8, ankle_right: 0.5, foot_in_air: none}
  52.6 s  feel() -> {lean_ahead_deg: -1.6, lean_left_deg: 1.3, falling_ahead_deg_s: -10.6, falling_left_deg_s: -14.9, turning: -0.045, knee_left: -33.5, knee_right: 4, ankle_left: 0.9, ankle_right: -0.8, foot_in_air: none}
  52.7 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: 1, falling_ahead_deg_s: 7.1, falling_left_deg_s: -17.7, turning: -0.08, knee_left: -31.7, knee_right: 5.9, ankle_left: 2.2, ankle_right: -0.3, foot_in_air: none}
  52.7 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: 0.6, falling_ahead_deg_s: 11.3, falling_left_deg_s: -27.4, turning: 0.014, knee_left: -29.4, knee_right: 6.4, ankle_left: 3.9, ankle_right: -0, foot_in_air: none}
  52.7 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 0.1, falling_ahead_deg_s: 8.1, falling_left_deg_s: -33.9, turning: 0.171, knee_left: -24.6, knee_right: 6.8, ankle_left: 6, ankle_right: 0.6, foot_in_air: left}
  52.7 s  look() -> {me: [5.3, -0.25, 0.36], seen: 77 % of the map}
  52.7 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 0.1, falling_ahead_deg_s: 6.7, falling_left_deg_s: -30.9, turning: 0.138, knee_left: -25, knee_right: 6.6, ankle_left: 6.2, ankle_right: 0.5, foot_in_air: left}
  52.7 s  where() -> {x: 5.27, y: -0.263, heading: 0.344, seconds: 52.7}
  52.7 s  walk(0.25, 0, -0.15)
  52.7 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: -0.3, falling_ahead_deg_s: -2, falling_left_deg_s: -1.8, turning: 0.166, knee_left: -23.1, knee_right: -5.2, ankle_left: 6.4, ankle_right: 14.7, foot_in_air: left}
  52.7 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: -0.2, falling_ahead_deg_s: 14.8, falling_left_deg_s: 14.3, turning: -0.177, knee_left: -20.2, knee_right: -4.2, ankle_left: 4.7, ankle_right: 22.1, foot_in_air: left}
  52.8 s  feel() -> {lean_ahead_deg: -1, lean_left_deg: 0, falling_ahead_deg_s: 17.2, falling_left_deg_s: 7.6, turning: -0.214, knee_left: -18.7, knee_right: -1.4, ankle_left: 4.2, ankle_right: 24.5, foot_in_air: left}
  52.8 s  feel() -> {lean_ahead_deg: -0.5, lean_left_deg: 0.1, falling_ahead_deg_s: 28.2, falling_left_deg_s: -0.9, turning: -0.277, knee_left: -16.5, knee_right: -3.5, ankle_left: 2.6, ankle_right: 23, foot_in_air: left}
  52.8 s  feel() -> {lean_ahead_deg: 0.2, lean_left_deg: -0, falling_ahead_deg_s: 31.3, falling_left_deg_s: -2.9, turning: -0.322, knee_left: -12.6, knee_right: -8.8, ankle_left: 1.8, ankle_right: 15.7, foot_in_air: left}
  52.8 s  look() -> {me: [5.33, -0.28, 0.33], seen: 78 % of the map}
  52.8 s  feel() -> {lean_ahead_deg: 0.2, lean_left_deg: -0, falling_ahead_deg_s: 32.2, falling_left_deg_s: -4.9, turning: -0.319, knee_left: -12.5, knee_right: -8.6, ankle_left: 2.7, ankle_right: 16.2, foot_in_air: left}
  52.8 s  where() -> {x: 5.32, y: -0.279, heading: 0.33, seconds: 52.8}
  52.8 s  feel() -> {lean_ahead_deg: 1.1, lean_left_deg: -0, falling_ahead_deg_s: 45, falling_left_deg_s: 1.5, turning: 0.135, knee_left: -11.2, knee_right: -12, ankle_left: 4.7, ankle_right: 11.5, foot_in_air: left}
  52.8 s  feel() -> {lean_ahead_deg: 2.1, lean_left_deg: -0.1, falling_ahead_deg_s: 51.2, falling_left_deg_s: -3.1, turning: -0.046, knee_left: -5.8, knee_right: -11, ankle_left: 5.4, ankle_right: 8.2, foot_in_air: left}
  52.9 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0, falling_ahead_deg_s: 34.5, falling_left_deg_s: 5.5, turning: -0.05, knee_left: -3.4, knee_right: -11.4, ankle_left: 7.8, ankle_right: 8.1, foot_in_air: left}
  52.9 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0, falling_ahead_deg_s: 17.2, falling_left_deg_s: -0.1, turning: -0.018, knee_left: -2.3, knee_right: -11.7, ankle_left: 9.2, ankle_right: 8, foot_in_air: left}
  52.9 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 0, falling_ahead_deg_s: 9, falling_left_deg_s: -4.5, turning: -0.229, knee_left: -0.4, knee_right: -10.4, ankle_left: 13.1, ankle_right: 9.3, foot_in_air: left}
  52.9 s  look() -> {me: [5.34, -0.28, 0.32], seen: 76 % of the map}
  52.9 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 0, falling_ahead_deg_s: 6.7, falling_left_deg_s: -3, turning: -0.234, knee_left: -0.4, knee_right: -11.5, ankle_left: 13, ankle_right: 8.7, foot_in_air: left}
  52.9 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  52.9 s  where() -> {x: 5.34, y: -0.294, heading: 0.326, seconds: 52.9}
  52.9 s  feel() -> {lean_ahead_deg: 4, lean_left_deg: -0.1, falling_ahead_deg_s: 14.2, falling_left_deg_s: -11.5, turning: -0.064, knee_left: -2.1, knee_right: -11.2, ankle_left: 14.2, ankle_right: 6.4, foot_in_air: left}
  52.9 s  feel() -> {lean_ahead_deg: 4.3, lean_left_deg: -0.2, falling_ahead_deg_s: 4.6, falling_left_deg_s: -4.4, turning: -0.083, knee_left: -1.5, knee_right: -14, ankle_left: 15.7, ankle_right: 4.8, foot_in_air: left}
  53.0 s  feel() -> {lean_ahead_deg: 4, lean_left_deg: -0.2, falling_ahead_deg_s: -27, falling_left_deg_s: 1, turning: -0.24, knee_left: -3.9, knee_right: -15.7, ankle_left: 16.6, ankle_right: 3.4, foot_in_air: left}
  53.0 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: -0.1, falling_ahead_deg_s: -32.5, falling_left_deg_s: -1, turning: -0.3, knee_left: -4.5, knee_right: -14, ankle_left: 14.1, ankle_right: 4.1, foot_in_air: left}
  53.0 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.2, falling_ahead_deg_s: -24.1, falling_left_deg_s: -6.9, turning: -0.409, knee_left: -8.5, knee_right: -13.7, ankle_left: 12.1, ankle_right: 6.1, foot_in_air: left}
  53.0 s  look() -> {me: [5.36, -0.29, 0.3], seen: 76 % of the map}
  53.0 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: -0.2, falling_ahead_deg_s: -23.8, falling_left_deg_s: -7.6, turning: -0.388, knee_left: -8.1, knee_right: -13.4, ankle_left: 10.8, ankle_right: 6, foot_in_air: left}
  53.0 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  53.0 s  where() -> {x: 5.36, y: -0.29, heading: 0.304, seconds: 53}
  53.0 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: -0.4, falling_ahead_deg_s: -27.1, falling_left_deg_s: -13.5, turning: -0.497, knee_left: -9.5, knee_right: -18.2, ankle_left: 4.7, ankle_right: 4.3, foot_in_air: left}
  53.0 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: -0.5, falling_ahead_deg_s: -22, falling_left_deg_s: 1.2, turning: -0.333, knee_left: -3.9, knee_right: -21.3, ankle_left: -0.7, ankle_right: 5.4, foot_in_air: left}
  53.1 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: -0.5, falling_ahead_deg_s: -22.6, falling_left_deg_s: -2.6, turning: -0.378, knee_left: -2.1, knee_right: -26.4, ankle_left: -0.1, ankle_right: 4.3, foot_in_air: left}
  53.1 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: -0.5, falling_ahead_deg_s: -23.4, falling_left_deg_s: -2.5, turning: -0.33, knee_left: 0.2, knee_right: -30.8, ankle_left: -0.5, ankle_right: 1.1, foot_in_air: left}
  53.1 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: -0.5, falling_ahead_deg_s: -15.5, falling_left_deg_s: -6.2, turning: -0.434, knee_left: 1.2, knee_right: -31.9, ankle_left: 0.6, ankle_right: 0.2, foot_in_air: left}
  53.1 s  look() -> {me: [5.38, -0.3, 0.25], seen: 79 % of the map}
  53.1 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: -0.5, falling_ahead_deg_s: -17, falling_left_deg_s: -2, turning: -0.466, knee_left: 0.7, knee_right: -32.3, ankle_left: 0.7, ankle_right: -0, foot_in_air: left}
  53.1 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  53.1 s  where() -> {x: 5.38, y: -0.252, heading: 0.271, seconds: 53.1}
  53.1 s  feel() -> {lean_ahead_deg: 0.2, lean_left_deg: -0.6, falling_ahead_deg_s: -22.7, falling_left_deg_s: -1.3, turning: -0.27, knee_left: 1.1, knee_right: -35.2, ankle_left: 0.4, ankle_right: 1.2, foot_in_air: left}
  53.1 s  feel() -> {lean_ahead_deg: -0.4, lean_left_deg: -0.6, falling_ahead_deg_s: -32.2, falling_left_deg_s: -0.6, turning: -0.284, knee_left: 3.2, knee_right: -36.4, ankle_left: -0.2, ankle_right: 0, foot_in_air: left}
  53.2 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: -0.6, falling_ahead_deg_s: -35.1, falling_left_deg_s: 8.1, turning: -0.513, knee_left: 4.6, knee_right: -37.3, ankle_left: 0, ankle_right: -1, foot_in_air: left}
  53.2 s  feel() -> {lean_ahead_deg: -1.7, lean_left_deg: -0.5, falling_ahead_deg_s: -12.4, falling_left_deg_s: 12.8, turning: -0.587, knee_left: 4.6, knee_right: -35.6, ankle_left: 0.8, ankle_right: -0.1, foot_in_air: none}
  53.2 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: -0.3, falling_ahead_deg_s: -9.7, falling_left_deg_s: 11.3, turning: -0.377, knee_left: 5.2, knee_right: -31.3, ankle_left: -0.4, ankle_right: 0.6, foot_in_air: none}
  53.2 s  look() -> {me: [5.4, -0.23, 0.23], seen: 79 % of the map}
  53.2 s  feel() -> {lean_ahead_deg: -2, lean_left_deg: -0.3, falling_ahead_deg_s: -9.6, falling_left_deg_s: 15.1, turning: -0.364, knee_left: 4.9, knee_right: -31.1, ankle_left: -0.4, ankle_right: -0.9, foot_in_air: none}
  53.2 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  53.2 s  where() -> {x: 5.4, y: -0.24, heading: 0.213, seconds: 53.2}
  53.2 s  feel() -> {lean_ahead_deg: -2.3, lean_left_deg: -0.1, falling_ahead_deg_s: -10.4, falling_left_deg_s: 15.6, turning: -0.404, knee_left: 7.1, knee_right: -30.9, ankle_left: 0.3, ankle_right: 1.5, foot_in_air: none}
  53.2 s  feel() -> {lean_ahead_deg: -2.7, lean_left_deg: 0.1, falling_ahead_deg_s: -17.7, falling_left_deg_s: 17.6, turning: -0.409, knee_left: 8, knee_right: -32, ankle_left: 0.2, ankle_right: 1.8, foot_in_air: none}
  53.3 s  feel() -> {lean_ahead_deg: -2.9, lean_left_deg: 0.6, falling_ahead_deg_s: -5.2, falling_left_deg_s: 30.4, turning: -0.253, knee_left: 6.7, knee_right: -31.5, ankle_left: -0.9, ankle_right: 1.3, foot_in_air: right}
  53.3 s  feel() -> {lean_ahead_deg: -2.8, lean_left_deg: 1.4, falling_ahead_deg_s: 12, falling_left_deg_s: 40.1, turning: -0.189, knee_left: -0.2, knee_right: -28, ankle_left: 7, ankle_right: -0.1, foot_in_air: right}
  53.3 s  feel() -> {lean_ahead_deg: -2.5, lean_left_deg: 1.4, falling_ahead_deg_s: 10.8, falling_left_deg_s: -36.3, turning: -0.18, knee_left: -18.1, knee_right: -21.9, ankle_left: 11.9, ankle_right: -0.1, foot_in_air: right}
  53.3 s  look() -> {me: [5.42, -0.2, 0.21], seen: 79 % of the map}
  53.3 s  feel() -> {lean_ahead_deg: -2.5, lean_left_deg: 1.4, falling_ahead_deg_s: 11.2, falling_left_deg_s: -36.1, turning: -0.181, knee_left: -18.2, knee_right: -21.6, ankle_left: 12.9, ankle_right: -0.1, foot_in_air: right}
```
