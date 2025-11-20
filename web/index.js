async function listenAndRespond() {
    eel.greetings()();
    let command = await eel.start_voice_assistant()();
    // process command if needed
}

function closeWindow() {
    eel.quit_app()();
}

listenAndRespond();
