# keep-goal-and-read-ground-ahead

Owner: eyes. Builds on a skill we have.

## When
From the start until the robot stands at the orange pole.

## Start
Standing still and upright, camera and depth working, pole not yet confirmed.

## Steps
- Find the orange pole; if it is not in view, turn the whole body slowly.
- Store its direction and distance.
- Read the ground between here and there: stones, slope, edges down or up.
- Pass ground type and next edge to the legs before they reach it.
- While moving, update the pole position when the body is steady and carry it on from own movement when it is hidden.
- Near the pole, confirm distance and tell the legs to stop.

## It worked when
The pole distance shrinks steadily, its direction stays near the middle, and the ground felt by the feet fits what was announced.

## If it fails
- If the pole is lost, keep the last direction for a short way, then stop and turn to search.
- If the ground does not fit the announcement, tell the legs to slow down and look again.
- If depth and picture disagree about an edge, treat it as an edge.
