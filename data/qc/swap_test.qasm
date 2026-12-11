OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];
creg c[1];
h q[2];
cswap q[2],q[0],q[1];
h q[2];
x q[2];
measure q[2] -> c[0];