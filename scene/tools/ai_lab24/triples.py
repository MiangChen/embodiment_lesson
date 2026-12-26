def grid(aisle,first,pitch):
 half=aisle/2
 xs=[half+.75+1.5*i for i in range(3)]
 return [(round(x,3),round(first+pitch*i,3),0) for i in range(4) for x in [-xs[2],-xs[1],-xs[0],*xs]]
