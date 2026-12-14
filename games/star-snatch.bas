10 v=53248:poke v+32,0:poke v+33,6
20 print chr$(147)"           midnight bandit"
21 print "     star snatch     score 0/5"
22 for i=1 to 29:poke 1110+rnd(1)*380,46:next
25 for i=1784 to 1823:poke i,102:next
30 poke 2040,13
40 for i=832 to 894:read a:poke i,a:next
50 poke v+37,15:poke v+38,1:poke v+39,0
60 poke v+28,1:poke v+23,1
70 poke v+29,1
72 poke v+21,1
74 poke v+1,159:poke v,144
75 for i=1 to 5:poke 1824+i*6,48+i:next
76 for r=1 to 5
80 t=1+int(rnd(1)*5)
81 d=int(rnd(1)*3)-1:if t+d<1 or t+d>5 then 81
82 p=1224+t*6
83 poke p,42:poke p+54272,7
84 poke p+40+d,61+d
90 get k$:x=val(k$)
92 if x<1 or x>5 then 90
94 poke v,x*48:poke p+40+d,32
100 for i=1 to 6:poke p,32:p=p+40+d
101 poke p,42:poke p+54272,7
102 for j=1 to 80:next:next
103 poke p,32:c=2
104 if x=t+d then s=s+1:c=5
105 poke v+32,c:poke 1895+r,42:poke 56167+r,c
106 poke 1091,48+s
110 for j=1 to 200:next
115 poke v+32,0:next r
120 print "     play again? hit y"
121 get k$:if k$="" then 121
122 if k$="y" then run
123 end
200 data 0,64,4,1,80,84,1,149,100,1,149,100
204 data 1,85,84,1,245,244,6,165,169,6,229,185
208 data 6,175,169,7,234,189,1,250,244,0,127,208
212 data 160,95,80,161,95,84,81,95,84,82,95,88
216 data 42,85,88,41,85,84,5,85,84,0,160,160
220 data 2,160,168
