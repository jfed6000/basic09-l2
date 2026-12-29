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
send bye
