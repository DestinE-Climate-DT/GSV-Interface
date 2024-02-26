# Custom functions to easily explore LOG files created by DQC
#
# dqc-summary will group the results by profile and report a general
# status for each profile
#
# dqc-errors will report all WARNINGS and ERRORS with colored syntax


function dqc-summary() {
        cat $@ | grep " profile:" | GREP_COLOR='01;31' egrep --color=always 'ERROR|$' | GREP_COLOR='01;33' egrep -i --color=always 'WARNING|$' | GREP_COLOR='01;32' egrep -i --color=always 'INFO|$'
}

function dqc-errors() {
        cat $@ | grep -E "ERROR|WARNING" | GREP_COLOR='01;33' egrep --color=always 'WARNING|$' | GREP_COLOR='01;31' egrep -i --color=always 'ERROR|$'
}
