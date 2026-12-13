10 v=53248:poke v+32,0:poke v+33,6
20 print chr$(147)"           midnight bandit"
22 for i=1 to 29:poke 1110+rnd(1)*380,46:next
25 for i=1784 to 1823:poke i,102:next
30 poke 2040,13
40 for i=832 to 894:read a:poke i,a:next
50 poke v+37,15:poke v+38,1:poke v+39,0
60 poke v+28,1:poke v+23,1
70 poke v+29,1
72 poke v+21,1
74 x=145
80 t=30+int(rnd(1)*220)
90 x=x+sgn(t-x)
92 poke v,x
94 poke v+1,159+2*sin(x)
100 for j=1 to 24:next:if x<>t then 90
110 for j=1 to 500:next
115 get k$:if k$="" then 80
120 end
200 data 0,64,4,1,80,84,1,149,100,1,149,100
204 data 1,85,84,1,245,244,6,165,169,6,229,185
208 data 6,175,169,7,234,189,1,250,244,0,127,208
212 data 160,95,80,161,95,84,81,95,84,82,95,88
216 data 42,85,88,41,85,84,5,85,84,0,160,160
220 data 2,160,168
