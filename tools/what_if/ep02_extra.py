"""extra pictures for long shots: shot id -> list of extra image ids (shown in order, the shot is split at sentence boundaries)"""
EXTRA = {'D12':['D12x'],'D15':['D15x'],'Y3':['Y3x1','Y3x2'],'W3':['W3x'],'W4':['W4x'],'W5':['W5x'],'W6':['W6x'],'M4':['M4x1','M4x2'],'J1':['J1x'],'J3':['J3x'],'J6':['J6x'],
 'K3':['K3x'],'K6':['K6x'],'V9':['V9x'],'V13':['V13x'],'T1':['T1x'],'T7':['T7x'],'P3':['P3x'],'P4':['P4x'],'P6':['P6x'],'Z2':['Z2x'],'Z3':['Z3x'],'Z4':['Z4x'],'Z5':['Z5x'],
 'Q2':['Q2x'],'Q3':['Q3x'],'O3':['O3x'],'O5':['O5x']}
# display order override (all ids), and phrases where each later picture starts
EXTRA_ORDER = {'M4': ['M4x1', 'M4', 'M4x2'], 'V13': ['V13x', 'V13'], 'P6': ['P6y', 'P6', 'P6x']}
EXTRA_AT = {'V13': ['The new workers'], 'P6': ['A garden with only', 'But one disease']}
