from sklearn.metrics import cohen_kappa_score

human = ['tie', 'B', 'tie', 'tie', 'tie', 'tie', 'tie', 'tie', 'tie', 'tie']
judge = ['tie', 'B', 'tie', 'tie', 'tie', 'tie', 'tie', 'tie', 'tie', 'tie']
kappa = cohen_kappa_score(human, judge)
print(f"Cohen's kappa: {kappa:.3f}")
