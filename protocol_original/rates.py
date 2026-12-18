# Design assumptions, not estimates
R,F,Q=.50,.01,.80
SHARES={'balanced':.5,'wiki':.0001,'registry':.001,'index':.01}
def floor(r,f):
    return Q*f/((1-Q)*r+Q*f) if r else None
if __name__=='__main__':
    for name,p in SHARES.items():
        t,b=p*R,(1-p)*F
        print(name,p,t,b,format(t/(t+b),'.3%'), 'max FPR',p*R*(1-Q)/(Q*(1-p)))
    print('minimum share',floor(R,F))
