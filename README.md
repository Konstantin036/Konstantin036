<a href="https://konstantin-malesevic.vercel.app">
  <picture>
    <source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="figure/field-still-narrow.webp">
    <source media="(prefers-reduced-motion: reduce)" srcset="figure/field-still.webp">
    <source media="(max-width: 600px)" srcset="figure/field-narrow.webp">
    <img src="figure/field.webp" width="100%" alt="Konstantin Malešević. The name appears in white out of blue and orange waves, a push from the left knocks it over letter by letter, and it recovers.">
  </picture>
</a>

I am a control engineer in Novi Sad, Serbia. I teach laboratory classes in Digital Control Systems and Optimization Methods at the Faculty of Technical Sciences, where I am also an M.Sc. student in Automatic Control.

Every pixel above is a [simulated pendulum](figure/field.py), up to 340,000 of them. Only the ones inside my name have a controller, so the name stands up out of the chaos and recovers when it is pushed. The others are coupled to their neighbours by a weak drag, which keeps the waves smooth. On [my site](https://konstantin-malesevic.vercel.app) the simulation is live: you can push it yourself, or switch the controllers off.

## The workshop

<a href="https://konstantin-malesevic.vercel.app">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="figure/workshop.jpg">
    <img src="figure/workshop.webp" width="100%" alt="Computer animation. In a large workshop white letters sort themselves into the name Konstantin Malešević, a rover brings a robot arm, and the arm puts the accents in place.">
  </picture>
</a>

A rover, a small car, a conveyor and a robot arm put my name together. This is computer animation, made from the ideas of my projects. The whole film and more of the workshop are on [my site](https://konstantin-malesevic.vercel.app).

## One pendulum, up close

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="figure/pendulum-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="figure/pendulum-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="figure/pendulum-dark.svg">
  <img src="figure/pendulum-light.svg" alt="Simulated inverted pendulum drawn as one stroke every 20 ms: it swings up, is caught upright after 2.6 s, recovers from a push at 4 s, falls after a harder push at 6.6 s and swings up again. Bars below show the control force.">
</picture>

The same controller, now with friction on the cart: it swings the pole up and balances it with a discrete LQR every 10 ms. It recovers from the first push. The second is too hard, so the pole falls and is swung up again. The horizontal axis is time, so the movement of the cart is not drawn. [Code](figure/pendulum.py).

## Digital control with hardware in the loop

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="figure/loop-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="figure/loop-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="figure/loop-dark.svg">
  <img src="figure/loop-light.svg" alt="A TI F28379D microcontroller running a PID controller in C exchanges analogue signals with a Typhoon HIL404 that simulates a DC/DC converter in real time.">
</picture>

In these laboratory exercises students write a PID controller in C and close the loop around a power converter that is simulated in real time. The controller runs on a real microcontroller, so quantisation, sampling and actuator limits are part of the exercise. I prepare the exercises, the project code and the documentation: [code](https://github.com/Konstantin036/dus-lab), [documentation in Serbian](https://konstantin036.github.io/dus-lab/).

## Reinforcement learning for driving, B.Sc. thesis

Four algorithms were trained to follow a planned route through a city in the CARLA simulator, stay in the lane and stop at red lights. Each had about 150,000 training steps. This is how [every evaluation drive](figure/thesis_evaluation.csv) ended:

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="figure/drives-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="figure/drives-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="figure/drives-dark.svg">
  <img src="figure/drives-light.svg" alt="Outcomes of ten evaluation drives per algorithm. SAC: 4 arrived, 6 ran a red light. TD3: 3 arrived, 5 ran out of time, 2 collided. DDPG: 3 arrived, 2 ran a red light, 4 collided, 1 stalled. PPO: 1 arrived, 7 ran a red light, 2 collided. Mean distance from the route: 0.56, 0.56, 1.76 and 0.87 metres.">
</picture>

SAC and PPO failed mostly at red lights. TD3 ran none, but it ran out of time in five drives and collided in two. Ten drives per algorithm are enough to see how they fail, not to rank them precisely.

## Competitions

| Year | Competition | Result |
|---|---|---|
| 2026 | Bosch Future Mobility Challenge, 1:10 autonomous car | Semifinal, led team NacionalnaKlasa |
| 2026 | CICSIC, cooling data centres with urban wastewater | 1st in the Serbian round, Idea Stage, team of seven |
| 2025 | European Rover Challenge, ROS 2 navigation | 7th of more than 80 teams, with NSpace |
| 2025 | EESTech Challenge, gripper with PID and fuzzy control | 4th in the European final, after 1st in the local round with a thermostat |

[Site](https://konstantin-malesevic.vercel.app) · [LinkedIn](https://www.linkedin.com/in/konstantin-male%C5%A1evi%C4%87-b872b3277) · [Email](mailto:kolemalesevic7@gmail.com)
