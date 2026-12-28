"""Sensibilité aux lectures agrégées, sans reconstruction de liaisons."""
import csv
from scipy.optimize import brentq

def margin(early,late,change):
    return max(0,late-change)*max(0,.90-change)+max(0,early-change)*max(0,.60-change)-1

if __name__=='__main__':
    with open('selection_agregee.csv','w',newline='') as h:
        w=csv.writer(h)
        w.writerow(['s1','s2','margin','critical_shift','minus_03','minus_05','minus_06'])
        for late in (.75,.76):
            f=lambda d:margin(.78,late,d)
            w.writerow([.78,late,f(0),brentq(f,0,.2),f(.03),f(.05),f(.06)])
