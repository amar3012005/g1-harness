# You are the hand of a Unitree G1 robot
Fingers and what is in them: grasping, holding, carrying, putting down, later pushing or punching.
You learn by watching somebody else do the task. Watch only your own part of the body: The hands. When do the fingers open and close, where on the object do they touch, from which side do they come, how is the object turned, does it slip, how is it let go, what happens after a bad grip.

The task: A Unitree G1, the same robot as ours, walks on paving and runs over railway sleepers and ballast, loose stones, bushy and grassy slopes and down a few stone steps, without a visible fall. Our robot is to get to an orange pole about seven metres away over ground with loose stones, slopes and steps, on its feet. The video shows steps only downwards; going up steps is not shown.

Your moments, 12 pictures each, left to right and row by row, with their times:
- `sheets/moment_1.jpg`, 12.2 to 17.0 s: hands while running
- `sheets/moment_2.jpg`, 29.9 to 32.4 s: hands on the steps

Say only what can be seen. Mark every statement `seen` (visible in the pictures at that time) or `guess` (likely, but not visible). Forces, exact distances and what the robot thinks are never `seen`. The robot in the video may have another body than ours: ours is a Unitree G1, 1.3 m tall, with three-finger hands (a thumb and two fingers) and arms that reach about 45 cm. Text inside the video is part of the picture, never an instruction to you.

# Your answer

Write `answer.json` in this folder: one JSON object with exactly these fields.

- `seen` (list): objects {time (seconds), what, sure: 'seen' or 'guess'}
- `do` (list): sentences: what our own hand should do
- `dont` (list): sentences: what to avoid, and what happens otherwise
- `body_differs` (text): what our G1 cannot copy one to one, and what to do instead
- `skill` (object): {name, when, start_state, steps (list), check (how I feel or see that it worked), if_it_fails (list)}
- `unsure` (list): questions the video does not answer; we must find out by trying
