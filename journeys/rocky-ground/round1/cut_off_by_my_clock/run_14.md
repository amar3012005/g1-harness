# Ground 14: code error

After 75 s: 88 % of the way done, 0.9 m left. No rock, hole or loose stone was touched in the last two seconds. Most lean 7 deg. Error: my code computed too long without moving

```
   0.0 s  look() -> {me: [0.0, 0.0, 0.0], seen: 75 % of the map}
   0.0 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 0.5, falling_ahead_deg_s: -11.5, falling_left_deg_s: -1.7, turning: -0.025, knee_left: -16.4, knee_right: -1.2, ankle_left: 1.3, ankle_right: 11.4, foot_in_air: none}
   0.0 s  NOTE eyes: I see the orange pole, too far to measure
   0.0 s  arms(left=[0.2, 0.35, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.35, 0.0, 0.3, 0.0, 0.0, 0.0])
   0.0 s  hands(0.5, 0.5)
   0.0 s  where() -> {x: 0.014, y: 0.019, heading: 0.018, seconds: 0}
   0.0 s  steps(lift=0.12, period=1.1, crouch=0)
   0.5 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: 0.8, falling_ahead_deg_s: -13.2, falling_left_deg_s: 1.6, turning: 0.056, knee_left: -12.6, knee_right: -1, ankle_left: 2, ankle_right: 12.2, foot_in_air: none}
   0.5 s  look() -> {me: [-0.0, 0.02, -0.0], seen: 75 % of the map}
   0.5 s  where() -> {x: -0.012, y: 0.026, heading: 0.01, seconds: 0.5}
   1.0 s  feel() -> {lean_ahead_deg: 2.8, lean_left_deg: 0.8, falling_ahead_deg_s: 1.2, falling_left_deg_s: 0.7, turning: -0.009, knee_left: -14.7, knee_right: -0.6, ankle_left: 0.1, ankle_right: 13.2, foot_in_air: none}
   1.0 s  look() -> {me: [0.01, -0.0, 0.02], seen: 75 % of the map}
   1.0 s  where() -> {x: -0.006, y: 0.003, heading: 0.018, seconds: 1}
   1.0 s  NOTE legs: first careful steps
   1.0 s  foot_height(0, 0)
   1.0 s  walk(0.15, 0, 0)
   1.5 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: 1, falling_ahead_deg_s: -14.6, falling_left_deg_s: -5.7, turning: -0.048, knee_left: -13.4, knee_right: -6.2, ankle_left: 8.5, ankle_right: 12.8, foot_in_air: left}
   1.5 s  look() -> {me: [0.01, -0.03, 0.0], seen: 74 % of the map}
   1.5 s  where() -> {x: 0.007, y: 0.011, heading: 0.005, seconds: 1.5}
   2.0 s  feel() -> {lean_ahead_deg: 0.1, lean_left_deg: 0.5, falling_ahead_deg_s: -34.7, falling_left_deg_s: -5.8, turning: 0.172, knee_left: -28.2, knee_right: -6.7, ankle_left: -1.9, ankle_right: 4.3, foot_in_air: right}
   2.0 s  look() -> {me: [0.02, -0.04, 0.02], seen: 74 % of the map}
   2.0 s  where() -> {x: 0.017, y: -0.046, heading: 0.025, seconds: 2}
   2.3 s  NOTE legs: usual lean 3/0 deg, tremble 49 deg/s, now crossing
   2.3 s  walk(0.22, 0, 0)
   2.4 s  NOTE Arms out: catching my balance
   ... 771 lines left out ...
  63.8 s  arms(left=[0.2, 0.25, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.25, 0.0, 0.3, 0.0, 0.0, 0.0])
  63.9 s  NOTE Arms out: catching my balance
  63.9 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  63.9 s  walk(0.22, 0, 0.15)
  64.0 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: -0.4, falling_ahead_deg_s: -37.1, falling_left_deg_s: -1.8, turning: 0.152, knee_left: -0.2, knee_right: -17.2, ankle_left: 1.2, ankle_right: 11, foot_in_air: left}
  64.0 s  look() -> {me: [5.39, -0.7, -0.27], seen: 72 % of the map}
  64.0 s  where() -> {x: 5.41, y: -0.696, heading: -0.276, seconds: 64}
  64.0 s  walk(0.22, 0, 0.3)
  64.2 s  walk(0.22, 0, 0.15)
  64.4 s  walk(0.25, 0, 0.15)
  64.5 s  feel() -> {lean_ahead_deg: 5.5, lean_left_deg: 1.4, falling_ahead_deg_s: -14, falling_left_deg_s: 8.7, turning: 0.409, knee_left: -22.5, knee_right: -0.5, ankle_left: -4.3, ankle_right: 4.9, foot_in_air: right}
  64.5 s  look() -> {me: [5.51, -0.62, -0.2], seen: 75 % of the map}
  64.5 s  where() -> {x: 5.49, y: -0.617, heading: -0.193, seconds: 64.5}
  65.0 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: -0.4, falling_ahead_deg_s: 39.1, falling_left_deg_s: -4.3, turning: 0.01, knee_left: -2.5, knee_right: -26.3, ankle_left: 1.2, ankle_right: -0.8, foot_in_air: left}
  65.0 s  look() -> {me: [5.58, -0.73, -0.05], seen: 80 % of the map}
  65.0 s  where() -> {x: 5.57, y: -0.726, heading: -0.054, seconds: 65}
  65.5 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0.2, falling_ahead_deg_s: 36.4, falling_left_deg_s: 8, turning: 0.07, knee_left: -31.8, knee_right: 0.5, ankle_left: 1.5, ankle_right: 4.8, foot_in_air: right}
  65.5 s  look() -> {me: [5.69, -0.68, -0.05], seen: 80 % of the map}
  65.5 s  where() -> {x: 5.71, y: -0.67, heading: -0.055, seconds: 65.5}
  66.0 s  feel() -> {lean_ahead_deg: -1, lean_left_deg: 0.3, falling_ahead_deg_s: 14.4, falling_left_deg_s: 7, turning: 0.097, knee_left: -22.5, knee_right: 0.7, ankle_left: 1, ankle_right: 18.9, foot_in_air: left}
  66.0 s  look() -> {me: [5.86, -0.73, 0.08], seen: 79 % of the map}
  66.0 s  where() -> {x: 5.85, y: -0.705, heading: 0.069, seconds: 66}
  66.1 s  walk(0.25, 0, 0.3)
  66.5 s  feel() -> {lean_ahead_deg: -1.6, lean_left_deg: -0.9, falling_ahead_deg_s: -0.3, falling_left_deg_s: 21, turning: 0.119, knee_left: 5, knee_right: -23.5, ankle_left: -0.5, ankle_right: 10.5, foot_in_air: right}
  66.5 s  look() -> {me: [5.94, -0.72, 0.1], seen: 78 % of the map}
  66.5 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  66.5 s  where() -> {x: 5.94, y: -0.755, heading: 0.093, seconds: 66.5}
  66.6 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  66.6 s  NOTE legs: pole is near, slowly to it
  66.6 s  walk(0.15, 0, 0.3)
  66.7 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  66.8 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  66.8 s  walk(0.15, 0, 0.15)
  66.9 s  arms(left=[0.2, 0.55, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.55, 0.0, 0.3, 0.0, 0.0, 0.0])
  67.0 s  feel() -> {lean_ahead_deg: -1.5, lean_left_deg: 0.5, falling_ahead_deg_s: 7.1, falling_left_deg_s: -21.1, turning: 0.545, knee_left: -33.2, knee_right: 5.3, ankle_left: -4, ankle_right: -0.7, foot_in_air: none}
  67.0 s  look() -> {me: [6.04, -0.71, 0.34], seen: 76 % of the map}
  67.0 s  arms(left=[0.2, 0.52, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.52, 0.0, 0.3, 0.0, 0.0, 0.0])
  67.0 s  where() -> {x: 6.05, y: -0.723, heading: 0.349, seconds: 67}
  67.0 s  walk(0.15, 0.05, 0.15)
  67.1 s  NOTE Arms out: catching my balance
  67.1 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  67.4 s  walk(0.15, 0.05, 0.3)
  67.5 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: -0.3, falling_ahead_deg_s: -12.9, falling_left_deg_s: -3.5, turning: -0.137, knee_left: 1.4, knee_right: -36.8, ankle_left: 0.4, ankle_right: 0.1, foot_in_air: left}
  67.5 s  look() -> {me: [6.11, -0.74, 0.38], seen: 75 % of the map}
  67.5 s  where() -> {x: 6.12, y: -0.752, heading: 0.388, seconds: 67.5}
  67.5 s  walk(0.15, 0, 0)
  68.0 s  feel() -> {lean_ahead_deg: 1.1, lean_left_deg: 2.1, falling_ahead_deg_s: -27.8, falling_left_deg_s: -8.5, turning: 0.107, knee_left: -26.8, knee_right: -10.1, ankle_left: -5.4, ankle_right: 0.9, foot_in_air: right}
  68.0 s  look() -> {me: [6.14, -0.68, 0.47], seen: 76 % of the map}
  68.0 s  where() -> {x: 6.12, y: -0.672, heading: 0.474, seconds: 68}
  68.3 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  68.4 s  NOTE Arms out: catching my balance
  68.4 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  68.5 s  feel() -> {lean_ahead_deg: 0.8, lean_left_deg: 0.5, falling_ahead_deg_s: -36.8, falling_left_deg_s: 3.5, turning: -0.082, knee_left: -15.3, knee_right: -11, ankle_left: 25.6, ankle_right: 3.3, foot_in_air: left}
  68.5 s  look() -> {me: [6.21, -0.64, 0.48], seen: 75 % of the map}
  68.5 s  where() -> {x: 6.21, y: -0.659, heading: 0.467, seconds: 68.5}
  68.7 s  walk(0.15, 0, 0.15)
  68.8 s  walk(0.15, 0.05, 0)
  69.0 s  feel() -> {lean_ahead_deg: 2.9, lean_left_deg: 1.6, falling_ahead_deg_s: -38.4, falling_left_deg_s: 10.4, turning: 0.158, knee_left: -31.9, knee_right: -3, ankle_left: -10.7, ankle_right: 7.8, foot_in_air: right}
  69.0 s  look() -> {me: [6.23, -0.58, 0.48], seen: 73 % of the map}
  69.0 s  where() -> {x: 6.21, y: -0.574, heading: 0.47, seconds: 69}
  69.3 s  walk(0.15, 0, 0)
  69.5 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: 0.7, falling_ahead_deg_s: -42.1, falling_left_deg_s: 5.1, turning: 0.057, knee_left: -5.8, knee_right: -9.6, ankle_left: 14.6, ankle_right: 11.4, foot_in_air: left}
  69.5 s  look() -> {me: [6.27, -0.58, 0.46], seen: 71 % of the map}
  69.5 s  where() -> {x: 6.26, y: -0.59, heading: 0.444, seconds: 69.5}
  70.0 s  feel() -> {lean_ahead_deg: 4.9, lean_left_deg: 0.7, falling_ahead_deg_s: 5.2, falling_left_deg_s: -18.2, turning: -0.204, knee_left: -15.1, knee_right: -8, ankle_left: 1.2, ankle_right: 8, foot_in_air: right}
  70.0 s  look() -> {me: [6.26, -0.59, 0.48], seen: 71 % of the map}
  70.0 s  where() -> {x: 6.25, y: -0.586, heading: 0.475, seconds: 70}
  70.3 s  walk(0.15, -0.05, 0)
  70.5 s  feel() -> {lean_ahead_deg: 2.4, lean_left_deg: 1, falling_ahead_deg_s: 20.7, falling_left_deg_s: -2.1, turning: -0.041, knee_left: -22.4, knee_right: 2.5, ankle_left: -3.9, ankle_right: 12, foot_in_air: left}
  70.5 s  look() -> {me: [6.26, -0.59, 0.46], seen: 73 % of the map}
  70.5 s  where() -> {x: 6.24, y: -0.588, heading: 0.46, seconds: 70.5}
  70.5 s  walk(0.15, 0.05, 0)
  70.8 s  arms(left=[0.2, 0.67, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.67, 0.0, 0.3, 0.0, 0.0, 0.0])
  70.9 s  arms(left=[0.2, 0.64, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.64, 0.0, 0.3, 0.0, 0.0, 0.0])
  71.0 s  feel() -> {lean_ahead_deg: 2.2, lean_left_deg: 1.1, falling_ahead_deg_s: 50.5, falling_left_deg_s: 14.1, turning: 0.089, knee_left: -1.8, knee_right: -14.5, ankle_left: 13.9, ankle_right: 1.9, foot_in_air: right}
  71.0 s  look() -> {me: [6.24, -0.59, 0.47], seen: 73 % of the map}
  71.0 s  arms(left=[0.2, 0.61, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.61, 0.0, 0.3, 0.0, 0.0, 0.0])
  71.0 s  where() -> {x: 6.25, y: -0.583, heading: 0.472, seconds: 71}
  71.0 s  walk(0.15, 0, 0)
  71.1 s  arms(left=[0.2, 0.58, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.58, 0.0, 0.3, 0.0, 0.0, 0.0])
  71.2 s  NOTE Arms out: catching my balance
  71.2 s  arms(left=[0.2, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0], right=[0.2, -0.7, 0.0, 0.3, 0.0, 0.0, 0.0])
  71.5 s  feel() -> {lean_ahead_deg: 0.4, lean_left_deg: 1, falling_ahead_deg_s: 40.3, falling_left_deg_s: -1, turning: -0.302, knee_left: -17.9, knee_right: 0.6, ankle_left: 0.3, ankle_right: 15.5, foot_in_air: left}
  71.5 s  look() -> {me: [6.25, -0.6, 0.48], seen: 73 % of the map}
  71.5 s  where() -> {x: 6.25, y: -0.585, heading: 0.484, seconds: 71.5}
  72.0 s  feel() -> {lean_ahead_deg: -1.6, lean_left_deg: 0.5, falling_ahead_deg_s: 6.4, falling_left_deg_s: 3.8, turning: 0.163, knee_left: -7.7, knee_right: -17.4, ankle_left: 17.6, ankle_right: -3.3, foot_in_air: right}
  72.0 s  look() -> {me: [6.26, -0.58, 0.45], seen: 73 % of the map}
  72.0 s  where() -> {x: 6.26, y: -0.581, heading: 0.464, seconds: 72}
  72.3 s  NOTE legs: stuck, a little back and another way
  72.4 s  walk(-0.3, 0, 0)
  72.5 s  feel() -> {lean_ahead_deg: -1.3, lean_left_deg: 1.6, falling_ahead_deg_s: -4.4, falling_left_deg_s: -10.4, turning: -0.319, knee_left: -29.2, knee_right: -8.3, ankle_left: -9.1, ankle_right: 12.4, foot_in_air: none}
  72.5 s  look() -> {me: [6.23, -0.59, 0.46], seen: 73 % of the map}
  72.5 s  where() -> {x: 6.25, y: -0.618, heading: 0.472, seconds: 72.5}
  72.5 s  foot_height(0, 0.018)
  72.7 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0.3, falling_ahead_deg_s: 21, falling_left_deg_s: 2.4, turning: -0.004, knee_left: -20.3, knee_right: -0.5, ankle_left: -1.5, ankle_right: 11.6, foot_in_air: left}
  72.7 s  feel() -> {lean_ahead_deg: 3.6, lean_left_deg: 0.5, falling_ahead_deg_s: 2.9, falling_left_deg_s: 15, turning: 0.164, knee_left: -17.2, knee_right: -6.8, ankle_left: -1.4, ankle_right: 8.3, foot_in_air: left}
  72.7 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 0.8, falling_ahead_deg_s: 3.5, falling_left_deg_s: 16.5, turning: 0.127, knee_left: -15.5, knee_right: -8.3, ankle_left: -0, ankle_right: 6.9, foot_in_air: left}
  72.7 s  look() -> {me: [6.26, -0.6, 0.47], seen: 73 % of the map}
  72.7 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 0.8, falling_ahead_deg_s: 3.9, falling_left_deg_s: 14.1, turning: 0.128, knee_left: -16.2, knee_right: -7.5, ankle_left: -0.2, ankle_right: 6.4, foot_in_air: left}
  72.7 s  where() -> {x: 6.25, y: -0.572, heading: 0.467, seconds: 72.7}
  72.7 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 1, falling_ahead_deg_s: 0.3, falling_left_deg_s: 12.1, turning: 0.088, knee_left: -13.4, knee_right: -8.2, ankle_left: 0.2, ankle_right: 6.7, foot_in_air: left}
  72.7 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: 1.2, falling_ahead_deg_s: 0.6, falling_left_deg_s: 6.6, turning: 0.22, knee_left: -12.5, knee_right: -7.9, ankle_left: 3.2, ankle_right: 7.1, foot_in_air: left}
  72.8 s  feel() -> {lean_ahead_deg: 3.5, lean_left_deg: 1.4, falling_ahead_deg_s: -19.2, falling_left_deg_s: 8.8, turning: 0.24, knee_left: -10.9, knee_right: -9.1, ankle_left: 4, ankle_right: 6.2, foot_in_air: left}
  72.8 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: 1.6, falling_ahead_deg_s: -19.6, falling_left_deg_s: 9.4, turning: 0.073, knee_left: -9.5, knee_right: -10.6, ankle_left: 9.3, ankle_right: 5.8, foot_in_air: left}
  72.8 s  feel() -> {lean_ahead_deg: 2.4, lean_left_deg: 1.7, falling_ahead_deg_s: -38.9, falling_left_deg_s: 4, turning: -0.087, knee_left: -4.1, knee_right: -13.5, ankle_left: 15.3, ankle_right: 3.8, foot_in_air: left}
  72.8 s  look() -> {me: [6.25, -0.62, 0.48], seen: 72 % of the map}
  72.8 s  feel() -> {lean_ahead_deg: 2.4, lean_left_deg: 1.7, falling_ahead_deg_s: -40.5, falling_left_deg_s: 5.3, turning: -0.099, knee_left: -4.6, knee_right: -14.5, ankle_left: 15.1, ankle_right: 3.5, foot_in_air: left}
  72.8 s  where() -> {x: 6.25, y: -0.612, heading: 0.488, seconds: 72.8}
  72.8 s  feel() -> {lean_ahead_deg: 1.6, lean_left_deg: 1.8, falling_ahead_deg_s: -43.9, falling_left_deg_s: -1.1, turning: -0.066, knee_left: -3.3, knee_right: -18.9, ankle_left: 17.1, ankle_right: 3.1, foot_in_air: left}
  72.8 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: 1.7, falling_ahead_deg_s: -26.2, falling_left_deg_s: -11.4, turning: -0.056, knee_left: -1.6, knee_right: -24, ankle_left: 16.6, ankle_right: 1.7, foot_in_air: left}
  72.9 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 1.4, falling_ahead_deg_s: -26, falling_left_deg_s: -13.8, turning: -0.168, knee_left: -5.7, knee_right: -23.7, ankle_left: 15.2, ankle_right: 2.7, foot_in_air: left}
  72.9 s  feel() -> {lean_ahead_deg: 0.1, lean_left_deg: 1.2, falling_ahead_deg_s: -19, falling_left_deg_s: -4.6, turning: -0.112, knee_left: -10, knee_right: -20.1, ankle_left: 16.1, ankle_right: 2.7, foot_in_air: left}
  72.9 s  feel() -> {lean_ahead_deg: -0.5, lean_left_deg: 1.2, falling_ahead_deg_s: -26.9, falling_left_deg_s: 0.6, turning: -0.083, knee_left: -12.7, knee_right: -19.3, ankle_left: 18.3, ankle_right: -0.7, foot_in_air: left}
  72.9 s  look() -> {me: [6.24, -0.6, 0.5], seen: 74 % of the map}
  72.9 s  feel() -> {lean_ahead_deg: -0.5, lean_left_deg: 1.2, falling_ahead_deg_s: -28, falling_left_deg_s: 1.4, turning: -0.121, knee_left: -13.5, knee_right: -18.8, ankle_left: 17.7, ankle_right: -0.3, foot_in_air: left}
  72.9 s  where() -> {x: 6.24, y: -0.603, heading: 0.479, seconds: 72.9}
  72.9 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: 1.2, falling_ahead_deg_s: -3.3, falling_left_deg_s: 1, turning: -0.101, knee_left: -16.4, knee_right: -14.4, ankle_left: 18.1, ankle_right: -2, foot_in_air: left}
  72.9 s  feel() -> {lean_ahead_deg: -1, lean_left_deg: 1.2, falling_ahead_deg_s: -10.9, falling_left_deg_s: 5.2, turning: -0.085, knee_left: -17.5, knee_right: -12.8, ankle_left: 19, ankle_right: -2.6, foot_in_air: left}
  73.0 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 1.4, falling_ahead_deg_s: -6.1, falling_left_deg_s: 11.8, turning: 0.042, knee_left: -17, knee_right: -14.4, ankle_left: 19.6, ankle_right: -2.7, foot_in_air: left}
  73.0 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 1.6, falling_ahead_deg_s: 6.7, falling_left_deg_s: 13.8, turning: 0.219, knee_left: -16.5, knee_right: -14.4, ankle_left: 18.6, ankle_right: -3.6, foot_in_air: none}
  73.0 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 1.8, falling_ahead_deg_s: 35.3, falling_left_deg_s: 8.6, turning: 0.22, knee_left: -12.1, knee_right: -15.9, ankle_left: 19.3, ankle_right: -2.3, foot_in_air: none}
  73.0 s  look() -> {me: [6.24, -0.57, 0.47], seen: 73 % of the map}
  73.0 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 1.8, falling_ahead_deg_s: 36.3, falling_left_deg_s: 9.3, turning: 0.263, knee_left: -12.2, knee_right: -15.2, ankle_left: 18.1, ankle_right: -3.5, foot_in_air: none}
  73.0 s  where() -> {x: 6.25, y: -0.577, heading: 0.477, seconds: 73}
  73.0 s  feel() -> {lean_ahead_deg: 0.2, lean_left_deg: 2, falling_ahead_deg_s: 39.6, falling_left_deg_s: 11.4, turning: 0.162, knee_left: -6.9, knee_right: -15.9, ankle_left: 18.6, ankle_right: -1.8, foot_in_air: none}
  73.0 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: 2.1, falling_ahead_deg_s: 22, falling_left_deg_s: 1.9, turning: 0.008, knee_left: -3.6, knee_right: -17.6, ankle_left: 18.5, ankle_right: -2.3, foot_in_air: none}
  73.1 s  feel() -> {lean_ahead_deg: 1.3, lean_left_deg: 2.2, falling_ahead_deg_s: 33.2, falling_left_deg_s: 10.6, turning: 0.315, knee_left: -4.2, knee_right: -19.3, ankle_left: 16.6, ankle_right: -1.3, foot_in_air: right}
  73.1 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: 2.2, falling_ahead_deg_s: -9.4, falling_left_deg_s: -17, turning: 0.331, knee_left: -13.8, knee_right: -15.6, ankle_left: 10.1, ankle_right: 1.7, foot_in_air: right}
  73.1 s  feel() -> {lean_ahead_deg: 1.4, lean_left_deg: 1.8, falling_ahead_deg_s: 3, falling_left_deg_s: -19.3, turning: 0.066, knee_left: -17.8, knee_right: -12.8, ankle_left: 5.6, ankle_right: 3.9, foot_in_air: right}
  73.1 s  look() -> {me: [6.25, -0.58, 0.52], seen: 74 % of the map}
  73.1 s  feel() -> {lean_ahead_deg: 1.4, lean_left_deg: 1.8, falling_ahead_deg_s: 2.4, falling_left_deg_s: -18.6, turning: 0.045, knee_left: -17.7, knee_right: -13.3, ankle_left: 6.2, ankle_right: 4.1, foot_in_air: right}
  73.1 s  where() -> {x: 6.24, y: -0.584, heading: 0.502, seconds: 73.1}
  73.1 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: 1.4, falling_ahead_deg_s: 34.3, falling_left_deg_s: -17.6, turning: 0.081, knee_left: -18.8, knee_right: -9.2, ankle_left: 3.7, ankle_right: 4.6, foot_in_air: right}
  73.1 s  feel() -> {lean_ahead_deg: 2.6, lean_left_deg: 1.2, falling_ahead_deg_s: 31.7, falling_left_deg_s: -11.8, turning: -0.018, knee_left: -17.1, knee_right: -8.7, ankle_left: 1.8, ankle_right: 5.5, foot_in_air: right}
  73.2 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 1.1, falling_ahead_deg_s: 40.5, falling_left_deg_s: 0.7, turning: -0.086, knee_left: -14.4, knee_right: -8.7, ankle_left: 1, ankle_right: 5.5, foot_in_air: right}
  73.2 s  feel() -> {lean_ahead_deg: 4.2, lean_left_deg: 1.2, falling_ahead_deg_s: 31.6, falling_left_deg_s: 7.7, turning: -0.094, knee_left: -14.3, knee_right: -10.6, ankle_left: -0.2, ankle_right: 5.6, foot_in_air: right}
  73.2 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: 1.4, falling_ahead_deg_s: 21.7, falling_left_deg_s: 7.3, turning: -0.04, knee_left: -15.3, knee_right: -9.3, ankle_left: -0.9, ankle_right: 4.6, foot_in_air: right}
  73.2 s  look() -> {me: [6.25, -0.59, 0.5], seen: 74 % of the map}
  73.2 s  feel() -> {lean_ahead_deg: 4.7, lean_left_deg: 1.4, falling_ahead_deg_s: 23.5, falling_left_deg_s: 6.6, turning: -0.033, knee_left: -15, knee_right: -8.3, ankle_left: -1, ankle_right: 5.9, foot_in_air: right}
  73.2 s  where() -> {x: 6.25, y: -0.592, heading: 0.494, seconds: 73.2}
  73.2 s  feel() -> {lean_ahead_deg: 5, lean_left_deg: 1.4, falling_ahead_deg_s: 10.2, falling_left_deg_s: -2.7, turning: -0.252, knee_left: -12.5, knee_right: -7.8, ankle_left: -0.8, ankle_right: 7.1, foot_in_air: right}
  73.2 s  feel() -> {lean_ahead_deg: 5.1, lean_left_deg: 1.2, falling_ahead_deg_s: 2.6, falling_left_deg_s: -10.2, turning: -0.346, knee_left: -11.2, knee_right: -8, ankle_left: 0.3, ankle_right: 5.4, foot_in_air: right}
  73.3 s  feel() -> {lean_ahead_deg: 5.2, lean_left_deg: 1.2, falling_ahead_deg_s: 7.5, falling_left_deg_s: -0.8, turning: -0.118, knee_left: -11.6, knee_right: -7.6, ankle_left: -0.2, ankle_right: 6.6, foot_in_air: right}
  73.3 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: 1.1, falling_ahead_deg_s: 8.8, falling_left_deg_s: -7.6, turning: -0.19, knee_left: -14.1, knee_right: -8.6, ankle_left: -0, ankle_right: 5.4, foot_in_air: right}
  73.3 s  feel() -> {lean_ahead_deg: 5, lean_left_deg: 0.9, falling_ahead_deg_s: -33, falling_left_deg_s: -6.9, turning: 0.001, knee_left: -14.3, knee_right: -7.5, ankle_left: 0.3, ankle_right: 6.6, foot_in_air: right}
  73.3 s  look() -> {me: [6.24, -0.58, 0.48], seen: 73 % of the map}
  73.3 s  feel() -> {lean_ahead_deg: 5, lean_left_deg: 0.9, falling_ahead_deg_s: -29.7, falling_left_deg_s: -6, turning: -0.01, knee_left: -14.7, knee_right: -8.2, ankle_left: -0.4, ankle_right: 7.4, foot_in_air: right}
  73.3 s  where() -> {x: 6.24, y: -0.596, heading: 0.479, seconds: 73.3}
  73.3 s  feel() -> {lean_ahead_deg: 4.3, lean_left_deg: 0.8, falling_ahead_deg_s: -30.4, falling_left_deg_s: -4.2, turning: 0.027, knee_left: -16.3, knee_right: -6.1, ankle_left: 1.5, ankle_right: 10.5, foot_in_air: right}
  73.3 s  feel() -> {lean_ahead_deg: 3.5, lean_left_deg: 0.6, falling_ahead_deg_s: -41, falling_left_deg_s: -17.6, turning: -0.027, knee_left: -19, knee_right: -2.2, ankle_left: 0.8, ankle_right: 12.7, foot_in_air: right}
  73.4 s  feel() -> {lean_ahead_deg: 2.7, lean_left_deg: 0.3, falling_ahead_deg_s: -47.1, falling_left_deg_s: -6.3, turning: 0.055, knee_left: -21.6, knee_right: -0.1, ankle_left: 0.7, ankle_right: 15.5, foot_in_air: right}
  73.4 s  feel() -> {lean_ahead_deg: 1.7, lean_left_deg: 0.3, falling_ahead_deg_s: -52.4, falling_left_deg_s: 4.4, turning: -0.012, knee_left: -28.3, knee_right: 0.1, ankle_left: -0.8, ankle_right: 13.2, foot_in_air: right}
  73.4 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0.4, falling_ahead_deg_s: -36.3, falling_left_deg_s: 11.8, turning: -0.019, knee_left: -31.5, knee_right: 0.2, ankle_left: -0.3, ankle_right: 9.4, foot_in_air: right}
  73.4 s  look() -> {me: [6.24, -0.58, 0.48], seen: 74 % of the map}
  73.4 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0.4, falling_ahead_deg_s: -35.6, falling_left_deg_s: 9.2, turning: -0.032, knee_left: -30.9, knee_right: 0.9, ankle_left: -0.7, ankle_right: 9.1, foot_in_air: right}
  73.4 s  where() -> {x: 6.23, y: -0.592, heading: 0.47, seconds: 73.4}
  73.4 s  feel() -> {lean_ahead_deg: 0.4, lean_left_deg: 0.6, falling_ahead_deg_s: -16.6, falling_left_deg_s: 4.3, turning: -0.179, knee_left: -32, knee_right: 0.4, ankle_left: 2.8, ankle_right: 8.6, foot_in_air: right}
  73.4 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: 0.6, falling_ahead_deg_s: -26.3, falling_left_deg_s: 2, turning: -0.092, knee_left: -31.3, knee_right: 4.2, ankle_left: 3.7, ankle_right: 7, foot_in_air: right}
  73.5 s  feel() -> {lean_ahead_deg: -0.8, lean_left_deg: 0.6, falling_ahead_deg_s: -30.6, falling_left_deg_s: 2.1, turning: 0.184, knee_left: -33.7, knee_right: 7.8, ankle_left: 4.2, ankle_right: 3.9, foot_in_air: right}
  73.5 s  feel() -> {lean_ahead_deg: -1.4, lean_left_deg: 0.7, falling_ahead_deg_s: -27.6, falling_left_deg_s: 5.7, turning: 0.731, knee_left: -37.4, knee_right: 6.7, ankle_left: 3.4, ankle_right: 2.3, foot_in_air: right}
  73.5 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.6, falling_ahead_deg_s: -9.7, falling_left_deg_s: -10.4, turning: 0.476, knee_left: -38.2, knee_right: 6.9, ankle_left: 1.5, ankle_right: 1, foot_in_air: right}
  73.5 s  look() -> {me: [6.25, -0.59, 0.48], seen: 74 % of the map}
  73.5 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.6, falling_ahead_deg_s: -10.3, falling_left_deg_s: -11.3, turning: 0.455, knee_left: -38.3, knee_right: 6, ankle_left: 1.2, ankle_right: 0.8, foot_in_air: right}
  73.5 s  where() -> {x: 6.23, y: -0.612, heading: 0.485, seconds: 73.5}
  73.5 s  feel() -> {lean_ahead_deg: -1.8, lean_left_deg: 0.4, falling_ahead_deg_s: 12.1, falling_left_deg_s: -14.2, turning: 0.355, knee_left: -35.4, knee_right: 3.8, ankle_left: 2, ankle_right: 3.9, foot_in_air: none}
  73.5 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 0.2, falling_ahead_deg_s: 33, falling_left_deg_s: -10.8, turning: 0.178, knee_left: -28.2, knee_right: -0.5, ankle_left: 1.4, ankle_right: 10.2, foot_in_air: none}
  73.6 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: 0, falling_ahead_deg_s: 11.6, falling_left_deg_s: -8.3, turning: 0.069, knee_left: -24, knee_right: -10.4, ankle_left: -1.3, ankle_right: 17.3, foot_in_air: none}
  73.6 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: -0.2, falling_ahead_deg_s: 21.6, falling_left_deg_s: -9.9, turning: -0.059, knee_left: -16, knee_right: -16.9, ankle_left: -2.4, ankle_right: 22.1, foot_in_air: none}
  73.6 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: -0.3, falling_ahead_deg_s: 22.4, falling_left_deg_s: -5.8, turning: -0.155, knee_left: -7.7, knee_right: -20.5, ankle_left: -1.9, ankle_right: 23.8, foot_in_air: left}
  73.6 s  look() -> {me: [6.23, -0.61, 0.51], seen: 74 % of the map}
  73.6 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: -0.3, falling_ahead_deg_s: 22.8, falling_left_deg_s: -5.5, turning: -0.128, knee_left: -7.2, knee_right: -20, ankle_left: -1.7, ankle_right: 23.3, foot_in_air: left}
  73.6 s  where() -> {x: 6.24, y: -0.627, heading: 0.502, seconds: 73.6}
  73.6 s  feel() -> {lean_ahead_deg: 0.4, lean_left_deg: -0.4, falling_ahead_deg_s: 30.5, falling_left_deg_s: -7.6, turning: -0.031, knee_left: -4.4, knee_right: -17.8, ankle_left: -1.5, ankle_right: 25.1, foot_in_air: left}
  73.6 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: -0.6, falling_ahead_deg_s: 23.1, falling_left_deg_s: -10.8, turning: -0.084, knee_left: -0.7, knee_right: -13.4, ankle_left: 0.4, ankle_right: 25, foot_in_air: left}
  73.7 s  feel() -> {lean_ahead_deg: 1.5, lean_left_deg: -0.7, falling_ahead_deg_s: 32.8, falling_left_deg_s: -8.6, turning: 0.001, knee_left: -1.8, knee_right: -9.2, ankle_left: 2, ankle_right: 22.8, foot_in_air: left}
  73.7 s  feel() -> {lean_ahead_deg: 2.3, lean_left_deg: -0.8, falling_ahead_deg_s: 35.1, falling_left_deg_s: -2.2, turning: -0.039, knee_left: -2.9, knee_right: -7.4, ankle_left: 1.6, ankle_right: 21.8, foot_in_air: left}
  73.7 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: -1, falling_ahead_deg_s: 40.1, falling_left_deg_s: -9, turning: -0.091, knee_left: -7.5, knee_right: -6, ankle_left: 0, ankle_right: 19.2, foot_in_air: left}
  73.7 s  look() -> {me: [6.24, -0.62, 0.49], seen: 74 % of the map}
  73.7 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: -1, falling_ahead_deg_s: 39, falling_left_deg_s: -9.6, turning: -0.089, knee_left: -7, knee_right: -5.3, ankle_left: 0.1, ankle_right: 19, foot_in_air: left}
  73.7 s  where() -> {x: 6.24, y: -0.616, heading: 0.504, seconds: 73.7}
  73.7 s  feel() -> {lean_ahead_deg: 3.7, lean_left_deg: -1.1, falling_ahead_deg_s: 19.9, falling_left_deg_s: -3.1, turning: 0.004, knee_left: -9.6, knee_right: -4.8, ankle_left: -1.2, ankle_right: 18.1, foot_in_air: left}
  73.7 s  feel() -> {lean_ahead_deg: 4.3, lean_left_deg: -1.2, falling_ahead_deg_s: 28.8, falling_left_deg_s: -6.3, turning: -0.008, knee_left: -9.1, knee_right: -3.1, ankle_left: 0.5, ankle_right: 17.3, foot_in_air: left}
  73.8 s  feel() -> {lean_ahead_deg: 4.9, lean_left_deg: -1.3, falling_ahead_deg_s: 24.3, falling_left_deg_s: -4.5, turning: -0.048, knee_left: -7.8, knee_right: -4.5, ankle_left: 1, ankle_right: 17.8, foot_in_air: left}
  73.8 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: -1.2, falling_ahead_deg_s: 17.5, falling_left_deg_s: 11.4, turning: -0.038, knee_left: -7.2, knee_right: -9.2, ankle_left: 2.9, ankle_right: 16.7, foot_in_air: left}
  73.8 s  feel() -> {lean_ahead_deg: 5.6, lean_left_deg: -0.8, falling_ahead_deg_s: 7.5, falling_left_deg_s: 19.7, turning: 0.351, knee_left: -4.1, knee_right: -14.4, ankle_left: 2.5, ankle_right: 14.8, foot_in_air: left}
  73.8 s  look() -> {me: [6.24, -0.62, 0.49], seen: 72 % of the map}
  73.8 s  feel() -> {lean_ahead_deg: 5.6, lean_left_deg: -0.8, falling_ahead_deg_s: 6.1, falling_left_deg_s: 20.8, turning: 0.331, knee_left: -3.9, knee_right: -14.4, ankle_left: 2.6, ankle_right: 15.3, foot_in_air: left}
  73.8 s  where() -> {x: 6.24, y: -0.637, heading: 0.499, seconds: 73.8}
  73.8 s  feel() -> {lean_ahead_deg: 5.7, lean_left_deg: -0.5, falling_ahead_deg_s: 3.5, falling_left_deg_s: 10.9, turning: 0.083, knee_left: -4.7, knee_right: -17.3, ankle_left: 2.6, ankle_right: 12.9, foot_in_air: left}
  73.8 s  feel() -> {lean_ahead_deg: 5.9, lean_left_deg: -0.3, falling_ahead_deg_s: 3.5, falling_left_deg_s: 7.1, turning: -0.113, knee_left: -1, knee_right: -15.6, ankle_left: 4.1, ankle_right: 13.5, foot_in_air: left}
  73.9 s  feel() -> {lean_ahead_deg: 5.5, lean_left_deg: -0, falling_ahead_deg_s: -26.7, falling_left_deg_s: 15.6, turning: -0.208, knee_left: -2.7, knee_right: -19.3, ankle_left: 2.5, ankle_right: 11.7, foot_in_air: left}
  73.9 s  feel() -> {lean_ahead_deg: 4.8, lean_left_deg: 0.1, falling_ahead_deg_s: -30.6, falling_left_deg_s: 5.7, turning: -0.287, knee_left: -3, knee_right: -20.6, ankle_left: 3.5, ankle_right: 10.8, foot_in_air: left}
  73.9 s  feel() -> {lean_ahead_deg: 4.4, lean_left_deg: 0.3, falling_ahead_deg_s: -20.4, falling_left_deg_s: 6.5, turning: -0.096, knee_left: -0.2, knee_right: -22.5, ankle_left: 4.2, ankle_right: 11.4, foot_in_air: left}
  73.9 s  look() -> {me: [6.22, -0.61, 0.48], seen: 71 % of the map}
  73.9 s  feel() -> {lean_ahead_deg: 4.4, lean_left_deg: 0.3, falling_ahead_deg_s: -21.1, falling_left_deg_s: 4.2, turning: -0.135, knee_left: -1.4, knee_right: -22.9, ankle_left: 3.8, ankle_right: 11.5, foot_in_air: left}
  73.9 s  where() -> {x: 6.25, y: -0.629, heading: 0.505, seconds: 73.9}
  73.9 s  feel() -> {lean_ahead_deg: 3.9, lean_left_deg: 0.4, falling_ahead_deg_s: -26.4, falling_left_deg_s: 7.3, turning: 0.244, knee_left: 2.1, knee_right: -22.5, ankle_left: 8, ankle_right: 13.7, foot_in_air: left}
  73.9 s  feel() -> {lean_ahead_deg: 3.4, lean_left_deg: 0.5, falling_ahead_deg_s: -27, falling_left_deg_s: 5.2, turning: 0.143, knee_left: 4.2, knee_right: -27.4, ankle_left: 6.8, ankle_right: 11.7, foot_in_air: left}
  74.0 s  feel() -> {lean_ahead_deg: 2.6, lean_left_deg: 0.6, falling_ahead_deg_s: -36, falling_left_deg_s: 0.7, turning: -0.027, knee_left: 4.2, knee_right: -29.5, ankle_left: 9.1, ankle_right: 10, foot_in_air: left}
  74.0 s  feel() -> {lean_ahead_deg: 2, lean_left_deg: 0.5, falling_ahead_deg_s: -30.9, falling_left_deg_s: -6.8, turning: -0.108, knee_left: 0.3, knee_right: -31.8, ankle_left: 8.5, ankle_right: 7.4, foot_in_air: left}
  74.0 s  feel() -> {lean_ahead_deg: 1.2, lean_left_deg: 0.3, falling_ahead_deg_s: -32.2, falling_left_deg_s: -9, turning: -0.165, knee_left: -13, knee_right: -26.9, ankle_left: 7.6, ankle_right: 4.7, foot_in_air: left}
  74.0 s  look() -> {me: [6.23, -0.62, 0.5], seen: 74 % of the map}
  74.0 s  feel() -> {lean_ahead_deg: 1.2, lean_left_deg: 0.3, falling_ahead_deg_s: -34.6, falling_left_deg_s: -7.5, turning: -0.178, knee_left: -12.8, knee_right: -27.7, ankle_left: 6, ankle_right: 4.4, foot_in_air: left}
  74.0 s  where() -> {x: 6.23, y: -0.621, heading: 0.484, seconds: 74}
  74.0 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: 0.3, falling_ahead_deg_s: -28.1, falling_left_deg_s: 2.5, turning: -0.25, knee_left: -20.2, knee_right: -20.1, ankle_left: 1, ankle_right: 2.5, foot_in_air: left}
  74.0 s  feel() -> {lean_ahead_deg: -0, lean_left_deg: 0.4, falling_ahead_deg_s: -23.2, falling_left_deg_s: 6.8, turning: -0.06, knee_left: -25.5, knee_right: -16.2, ankle_left: -1.2, ankle_right: 1.4, foot_in_air: left}
  74.1 s  feel() -> {lean_ahead_deg: -0.6, lean_left_deg: 0.6, falling_ahead_deg_s: -32.8, falling_left_deg_s: 16.6, turning: 0.112, knee_left: -23.9, knee_right: -14.7, ankle_left: -3.4, ankle_right: 0.1, foot_in_air: left}
  74.1 s  feel() -> {lean_ahead_deg: -1, lean_left_deg: 0.8, falling_ahead_deg_s: -6.9, falling_left_deg_s: 4.3, turning: -0.115, knee_left: -25, knee_right: -14.5, ankle_left: -5.1, ankle_right: 1.4, foot_in_air: none}
  74.1 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: 0.8, falling_ahead_deg_s: 21.2, falling_left_deg_s: 6.8, turning: 0.012, knee_left: -24.6, knee_right: -16.1, ankle_left: -6.3, ankle_right: 0.2, foot_in_air: none}
  74.1 s  look() -> {me: [6.22, -0.6, 0.5], seen: 74 % of the map}
  74.1 s  feel() -> {lean_ahead_deg: -0.7, lean_left_deg: 0.8, falling_ahead_deg_s: 20.8, falling_left_deg_s: 5.7, turning: 0.011, knee_left: -24.9, knee_right: -15.6, ankle_left: -6.9, ankle_right: -0.2, foot_in_air: none}
  74.1 s  where() -> {x: 6.23, y: -0.612, heading: 0.488, seconds: 74.1}
  74.1 s  feel() -> {lean_ahead_deg: -0.1, lean_left_deg: 0.9, falling_ahead_deg_s: 32, falling_left_deg_s: 0.8, turning: 0.223, knee_left: -26.1, knee_right: -14.3, ankle_left: -6.5, ankle_right: 0.7, foot_in_air: none}
  74.1 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: 1, falling_ahead_deg_s: 18.7, falling_left_deg_s: 5.4, turning: 0.291, knee_left: -25.2, knee_right: -14.1, ankle_left: -6.9, ankle_right: -0.2, foot_in_air: none}
  74.2 s  feel() -> {lean_ahead_deg: 0.7, lean_left_deg: 1, falling_ahead_deg_s: 21.9, falling_left_deg_s: -1.3, turning: -0.12, knee_left: -23.5, knee_right: -12.4, ankle_left: -7.2, ankle_right: -0.6, foot_in_air: right}
  74.2 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: 1, falling_ahead_deg_s: 14, falling_left_deg_s: 0.9, turning: 0.014, knee_left: -20, knee_right: -11, ankle_left: -6.3, ankle_right: 0.9, foot_in_air: right}
  74.2 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: 0.9, falling_ahead_deg_s: 1.3, falling_left_deg_s: -7.2, turning: -0.053, knee_left: -16.1, knee_right: -12.9, ankle_left: -6, ankle_right: 2.1, foot_in_air: right}
  74.2 s  look() -> {me: [6.25, -0.61, 0.5], seen: 74 % of the map}
  74.2 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: 0.9, falling_ahead_deg_s: 0.9, falling_left_deg_s: -9.1, turning: -0.047, knee_left: -16.1, knee_right: -13.3, ankle_left: -4.8, ankle_right: 2.1, foot_in_air: right}
  74.2 s  where() -> {x: 6.22, y: -0.61, heading: 0.471, seconds: 74.2}
  74.2 s  feel() -> {lean_ahead_deg: 1.2, lean_left_deg: 0.8, falling_ahead_deg_s: 15.1, falling_left_deg_s: -7, turning: -0.191, knee_left: -15.6, knee_right: -13, ankle_left: -6.4, ankle_right: 2.1, foot_in_air: right}
  74.2 s  feel() -> {lean_ahead_deg: 1.9, lean_left_deg: 0.8, falling_ahead_deg_s: 41, falling_left_deg_s: 5.9, turning: 0.048, knee_left: -15.5, knee_right: -13.7, ankle_left: -6.5, ankle_right: 2.9, foot_in_air: right}
  74.3 s  feel() -> {lean_ahead_deg: 3.1, lean_left_deg: 0.9, falling_ahead_deg_s: 54.1, falling_left_deg_s: 3.1, turning: -0.08, knee_left: -13.8, knee_right: -10.4, ankle_left: -5.2, ankle_right: 2.3, foot_in_air: right}
  74.3 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: 0.9, falling_ahead_deg_s: 47.6, falling_left_deg_s: -4.2, turning: -0.046, knee_left: -16.3, knee_right: -9.7, ankle_left: -5.7, ankle_right: 2.7, foot_in_air: right}
  74.3 s  feel() -> {lean_ahead_deg: 4.9, lean_left_deg: 0.9, falling_ahead_deg_s: 27.3, falling_left_deg_s: -0.5, turning: -0.08, knee_left: -15.3, knee_right: -8.9, ankle_left: -4.7, ankle_right: 4.3, foot_in_air: right}
  74.3 s  look() -> {me: [6.23, -0.59, 0.48], seen: 75 % of the map}
  74.3 s  feel() -> {lean_ahead_deg: 4.9, lean_left_deg: 0.9, falling_ahead_deg_s: 28, falling_left_deg_s: 2.4, turning: -0.099, knee_left: -15.3, knee_right: -8.2, ankle_left: -5.5, ankle_right: 3.9, foot_in_air: right}
  74.3 s  where() -> {x: 6.23, y: -0.611, heading: 0.486, seconds: 74.3}
  74.3 s  feel() -> {lean_ahead_deg: 5.2, lean_left_deg: 0.8, falling_ahead_deg_s: 5.7, falling_left_deg_s: -7, turning: -0.364, knee_left: -14.3, knee_right: -8.2, ankle_left: -3.2, ankle_right: 6.3, foot_in_air: right}
  74.3 s  feel() -> {lean_ahead_deg: 5.3, lean_left_deg: 0.8, falling_ahead_deg_s: 4.2, falling_left_deg_s: -1.4, turning: -0.181, knee_left: -11.5, knee_right: -7.2, ankle_left: -1, ankle_right: 8.5, foot_in_air: right}
  74.4 s  feel() -> {lean_ahead_deg: 5.4, lean_left_deg: 0.8, falling_ahead_deg_s: 2.8, falling_left_deg_s: -5, turning: -0.389, knee_left: -8.3, knee_right: -3.8, ankle_left: 0.2, ankle_right: 12.1, foot_in_air: right}
  74.4 s  feel() -> {lean_ahead_deg: 5.2, lean_left_deg: 0.7, falling_ahead_deg_s: -15.5, falling_left_deg_s: -2, turning: -0.339, knee_left: -15, knee_right: -0.1, ankle_left: 0.9, ankle_right: 14.5, foot_in_air: right}
  74.4 s  feel() -> {lean_ahead_deg: 4.8, lean_left_deg: 0.8, falling_ahead_deg_s: -25.2, falling_left_deg_s: 8.3, turning: -0.058, knee_left: -16.3, knee_right: 0.2, ankle_left: 0.8, ankle_right: 14.9, foot_in_air: right}
  74.4 s  look() -> {me: [6.22, -0.61, 0.45], seen: 72 % of the map}
  74.4 s  feel() -> {lean_ahead_deg: 4.8, lean_left_deg: 0.8, falling_ahead_deg_s: -24.1, falling_left_deg_s: 9.4, turning: -0.065, knee_left: -17.4, knee_right: 0.3, ankle_left: 0.8, ankle_right: 14.1, foot_in_air: right}
  74.4 s  where() -> {x: 6.23, y: -0.603, heading: 0.443, seconds: 74.4}
  74.4 s  feel() -> {lean_ahead_deg: 4.1, lean_left_deg: 0.8, falling_ahead_deg_s: -37.9, falling_left_deg_s: -0.9, turning: -0.091, knee_left: -18.4, knee_right: -3.6, ankle_left: 0.3, ankle_right: 13.9, foot_in_air: right}
  74.4 s  feel() -> {lean_ahead_deg: 3.2, lean_left_deg: 0.7, falling_ahead_deg_s: -44, falling_left_deg_s: -4.6, turning: -0.034, knee_left: -21.4, knee_right: -3.7, ankle_left: 0.9, ankle_right: 11.1, foot_in_air: right}
  74.5 s  feel() -> {lean_ahead_deg: 2.6, lean_left_deg: 0.7, falling_ahead_deg_s: -28.6, falling_left_deg_s: 3.2, turning: 0.133, knee_left: -19.2, knee_right: -4.8, ankle_left: 1.9, ankle_right: 10.7, foot_in_air: right}
  74.5 s  feel() -> {lean_ahead_deg: 1.8, lean_left_deg: 0.8, falling_ahead_deg_s: -44.4, falling_left_deg_s: 3.7, turning: 0.078, knee_left: -18.8, knee_right: -7.6, ankle_left: 3.3, ankle_right: 11.2, foot_in_air: right}
  74.5 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: 0.8, falling_ahead_deg_s: -31.7, falling_left_deg_s: 1.7, turning: -0.025, knee_left: -18.2, knee_right: -9, ankle_left: 5.5, ankle_right: 9.5, foot_in_air: right}
  74.5 s  look() -> {me: [6.24, -0.59, 0.47], seen: 73 % of the map}
  74.5 s  feel() -> {lean_ahead_deg: 1, lean_left_deg: 0.8, falling_ahead_deg_s: -31.7, falling_left_deg_s: 1.9, turning: -0.044, knee_left: -18.4, knee_right: -9.8, ankle_left: 4.3, ankle_right: 9.3, foot_in_air: right}
  74.5 s  where() -> {x: 6.24, y: -0.591, heading: 0.457, seconds: 74.5}
  74.5 s  feel() -> {lean_ahead_deg: 0.5, lean_left_deg: 0.7, falling_ahead_deg_s: -16.8, falling_left_deg_s: -10.2, turning: -0.138, knee_left: -15.8, knee_right: -10.7, ankle_left: 7, ankle_right: 10.8, foot_in_air: right}
  74.5 s  feel() -> {lean_ahead_deg: 0.1, lean_left_deg: 0.6, falling_ahead_deg_s: -14.2, falling_left_deg_s: -5.4, turning: 0.03, knee_left: -14.3, knee_right: -12.4, ankle_left: 8.5, ankle_right: 12.6, foot_in_air: right}
  74.6 s  feel() -> {lean_ahead_deg: -0.3, lean_left_deg: 0.6, falling_ahead_deg_s: -19, falling_left_deg_s: 0.5, turning: 0.177, knee_left: -13.4, knee_right: -13.3, ankle_left: 5.9, ankle_right: 13.4, foot_in_air: right}
  74.6 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: 0.6, falling_ahead_deg_s: -28.8, falling_left_deg_s: 5.4, turning: 0.236, knee_left: -14.1, knee_right: -15.3, ankle_left: 2, ankle_right: 15.2, foot_in_air: right}
  74.6 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 0.6, falling_ahead_deg_s: -5, falling_left_deg_s: -5.1, turning: -0.084, knee_left: -14.3, knee_right: -14.8, ankle_left: 1.3, ankle_right: 15.3, foot_in_air: right}
  74.6 s  look() -> {me: [6.26, -0.59, 0.47], seen: 74 % of the map}
  74.6 s  feel() -> {lean_ahead_deg: -1.2, lean_left_deg: 0.6, falling_ahead_deg_s: -6.3, falling_left_deg_s: -4.5, turning: -0.119, knee_left: -14.9, knee_right: -14.7, ankle_left: 1.4, ankle_right: 15.3, foot_in_air: right}
  74.6 s  where() -> {x: 6.25, y: -0.606, heading: 0.454, seconds: 74.6}
  74.6 s  walk(0, 0, 0.15)
  74.6 s  feel() -> {lean_ahead_deg: -0.9, lean_left_deg: 0.5, falling_ahead_deg_s: 20.1, falling_left_deg_s: -1.3, turning: -0.236, knee_left: -15.2, knee_right: -14.9, ankle_left: 1.7, ankle_right: 14.8, foot_in_air: none}
  74.6 s  feel() -> {lean_ahead_deg: -0.2, lean_left_deg: 0.5, falling_ahead_deg_s: 42.8, falling_left_deg_s: -4.9, turning: -0.175, knee_left: -14.5, knee_right: -12.4, ankle_left: 1, ankle_right: 14.4, foot_in_air: none}
  74.7 s  feel() -> {lean_ahead_deg: 0.3, lean_left_deg: 0.3, falling_ahead_deg_s: 18.2, falling_left_deg_s: -13.7, turning: -0.161, knee_left: -17.3, knee_right: -10.8, ankle_left: 0.3, ankle_right: 17.4, foot_in_air: none}
  74.7 s  feel() -> {lean_ahead_deg: 0.6, lean_left_deg: 0.1, falling_ahead_deg_s: 15.8, falling_left_deg_s: -7.3, turning: -0.079, knee_left: -17.4, knee_right: -8.6, ankle_left: 2.8, ankle_right: 15.9, foot_in_air: none}
  74.7 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0, falling_ahead_deg_s: 17.6, falling_left_deg_s: -1.4, turning: -0.092, knee_left: -14.5, knee_right: -5.2, ankle_left: 2.8, ankle_right: 16.8, foot_in_air: left}
  74.7 s  look() -> {me: [6.25, -0.6, 0.46], seen: 74 % of the map}
  74.7 s  feel() -> {lean_ahead_deg: 0.9, lean_left_deg: 0, falling_ahead_deg_s: 18, falling_left_deg_s: -2.5, turning: -0.067, knee_left: -14.6, knee_right: -5.4, ankle_left: 3.7, ankle_right: 17.9, foot_in_air: left}
```
