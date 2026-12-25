from .ratchet_challenges import SACRatchetChallengeLocations as R
from .titanium_bolts import SACTitaniumBoltLocations as T

# Menu text only: the T-Bolt a Ratchet mega challenge also awards, shown with the challenge's own reward.
CHALLENGE_BONUS_LOCATIONS = {
    R.MAX_SECURITY_CELLS_MEGA_CHALLENGE_CELLBLOCK: T.MAX_SECURITY_CELLS_1,
    R.THE_MESS_HALL_MEGA_CHALLENGE_CAFETERIA: T.THE_MESS_HALL_1,
    R.THE_EXERCISE_YARD_MEGA_CHALLENGE_PRISON_YARD: T.THE_EXERCISE_YARD_1,
    R.THE_SHOWERS_MEGA_CHALLENGE_SHOWER: T.THE_SHOWERS_1,
    R.PRISON_BREAKOUT_MEGA_CHALLENGE_BATTLE_ROYAL: T.PRISON_BREAKOUT_1,
}
