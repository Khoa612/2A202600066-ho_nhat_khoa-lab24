from sklearn.metrics import cohen_kappa_score

human = ['tie', 'B', 'B', 'B', 'tie', 'tie', 'tie', 'tie', 'tie', 'tie']
judge = ['tie', 'B', 'B', 'B', 'tie', 'tie', 'tie', 'tie', 'tie', 'tie']
kappa = cohen_kappa_score(human, judge)
print(f"Cohen's kappa: {kappa:.3f}")
