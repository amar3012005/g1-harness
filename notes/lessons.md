# Lessons about the body and the simulator

## Balance controller (GEAR-SONIC, frozen)
- Ignores step commands under about 0.2 m/s forward, 0.35 back, 0.28 sideways. Short moves need high, brisk steps (`small_step`).
- Forward, sideways and turning together spreads the feet and it kicks a leg up. `careful()` in `homes/robot.py` prevents it.
- Limited by delay far more than by noise: falls from about 20 ms sensing delay without compensation. A forward-model predictor removed those falls with a 10 % wrong model; with 20-30 % wrong it did not.
- Arms driven through it follow about 0.2 s late. `joint_rows` plays directly, without that delay, while standing.
- A waist order of 0.42 rad arrived at 0.18: check where joints are, not only where they were sent.

## Hands and grasping
- A held part slides along its long axis unless that axis is level. Squeeze hardly matters.
- 10° of palm or finger tilt can turn a side grip from 4-5 of 5 into 0-2 of 5.
- Fingers are weak (about 1.5 Nm). An 11 cm ball did not stay in one hand.
- An empty hard fist reads load 0.5; holding reads 0.9 or more.
- MuJoCo's default contacts let parts creep through fingers; an elliptic cone with impratio 10 stops it. **Not switched**: it changes every earlier number and needs an explicit decision.

## Touch
- Felt 20 ms after it happens. Cells feel about 40 % of the whole force on a mug: no skin between the arrays, on edges or on the back of the hand. No sideways pull is felt.

## Learning
- Saved moments are exact copies, so grip practice need not walk there again. A replay takes about 7 s.
- One-movement clips suit video learning far better than terrain clips.
- Compare a good and a bad run in detail before trying more settings.

## Seeing from video (sandbox)
- One camera gives weak depth: arm direction error 22-50° on rendered ground truth. More views help a lot (two at 90°, three spread); two opposed cameras are worse than one.
- The general tracker attenuates kicks and one-leg poses; those need their own policies.
