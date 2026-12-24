import sys
CF={
 'vector':(dict(),'warm'),
 'pendulum':(dict(sootamt=0.0),'x'),
 'sail':(dict(hullA=(.50,.50,.49),hullB=(.62,.62,.60),sootamt=.35,soot=(-1.0,3.5),wear=(.40,.34,.27),bricks=(1.15,.0999)),'x'),
 'trawler':(dict(hullA=(.075,.095,.115),hullB=(.125,.145,.165),soot=(1.6,3.2),wear=(.40,.30,.22),bricks=(.70,.30),yc=.1,zs=lambda m,Z:m('ADD',m('MULTIPLY',m('SUBTRACT',Z,2.62),1.7143),3.36)),'x'), 
 'phonon':(dict(hullA=(.070,.076,.088),hullB=(.125,.133,.150),sootamt=0.0,wear=(.52,.53,.55),bricks=(.42,.21)),'x'),
 'miser':(dict(hullA=(.040,.043,.050),hullB=(.075,.079,.088),soot=(1.9,3.2),sootamt=.5,wear=(.50,.47,.42),bricks=(.60,.24),zs=lambda m,Z:m('ADD',m('MULTIPLY',m('SUBTRACT',Z,2.30),1.846),3.36)),'x'),
 'meissner':(dict(hullA=(.085,.093,.110),hullB=(.150,.160,.180),sootamt=0.0,wear=(.54,.55,.57),bricks=(.50,.20),wfr=150),'x'),
}
