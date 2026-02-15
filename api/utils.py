STATS_LIST = [
    'knockdowns',
    'sig_str_attempted',
    'sig_str_actual',
    'sig_str_pct',
    'total_str_attempted',
    'total_str_actual',
    'takedowns_attempted',
    'takedowns_actual',
    'takedowns_pct',
    'sub_attempts',
    'reversals',
    'control',

    'head_attempted',
    'head_actual',
    'body_attempted',
    'body_actual',
    'leg_attempted',
    'leg_actual',
    'distance_attempted',
    'distance_actual',
    'clinch_attempted',
    'clinch_actual',
    'ground_attempted',
    'ground_actual',
]

# Dict Mapper Template

AVG_STAT_TEMPLATE = {
  "name": str,
  "totals": {
    "knockdowns": int,
    "sig_str_attempted": int,
    "sig_str_actual": int,
    "sig_str_pct": float,
    "total_str_attempted": int,
    "total_str_actual": int,
    "takedowns_attempted": int,
    "takedowns_actual": int,
    "takedowns_pct": float,
    "sub_attempts": int,
    "reversals": int,
    "control": str # <-- time?
  },
  "totals_per_round": {
    "n": {
      "knockdowns": int,
      "sig_str_attempted": int,
      "sig_str_actual": int,
      "sig_str_pct": float,
      "total_str_attempted": int,
      "total_str_actual": int,
      "takedowns_pct": float,
      "sub_attempts": int,
      "reversals": int,
      "control": str
    }
  },
  "sig_strikes_total": {
    "sig_str_attempted": int,
    "sig_str_actual": int,
    "sig_str_pct": float,
    "head_attempted": int,
    "head_actual": int,
    "body_attempted": int,
    "body_actual": int,
    "leg_attempted": int,
    "leg_actual": int,
    "distance_attempted": int,
    "distance_actual": int,
    "clinch_attempted": int,
    "clinch_actual": int,
    "ground_attempted": int,
    "ground_actual": int
  },
  "sig_strikes_by_round": {
    "n": {
      "sig_str_attempted": int,
      "sig_str_pct": float,
      "head_attempted": int,
      "head_actual": int,
      "body_attempted": int,
      "body_actual": int,
      "leg_attempted": int,
      "leg_actual": int,
      "distance_attempted": int,
      "distance_actual": int,
      "clinch_attempted": int,
      "clinch_actual": int,
      "ground_attempted": int,
      "ground_actual": int
    }
  }}



