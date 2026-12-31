* DEFUSE blocks and USE lines, done by l2b09cc: the same I-Code as when
* the editor did them (test/p5s), with no editor
start -t=/dd/l2b09/term.out
expect %READY
send load p8f.b09
expect %READY
send list main
expect %READY
send list show
expect %READY
* LIST shows the USE lines (DCUSE), but SAVE writes the joined lines, so
* the file loads with no DEFUSE blocks
send save* saved.b09 main show
expect %READY
send run main
expect %READY
* blocks last for one file: here shapes is unknown, and so is nothere
send load p8fb.b09
expect %READY
send list other
expect %READY
* a comment that starts with "!" lists as written (not as a USE line);
* a block with no END DEFUSE ends at the next PROCEDURE line, and its
* USE line is error 69 (nitros9-languages#33)
send load p8fc.b09
expect %READY
send list bang
expect %READY
send run two
expect %READY
* 16 blocks of 130 bytes: 13 fit in the 2K, and a USE of one left out
* is error 13 (not 32: Make would grow the workspace for that)
send load p8fd.b09
expect %READY
send bye
