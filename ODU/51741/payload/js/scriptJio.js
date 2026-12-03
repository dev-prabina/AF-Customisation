
var _glbClickEventEstablished = 0;
var _glbLoginQueryTid = 0;

/*
 * This function performs fetch API request to http server
 *
 * req_method: POST (only support POST currently)
 * url: format must start with /cgi-bin/cgi/, for example: /cgi-bin/cgi/token_update.cgi
 * data: data attached in http body encapsulated with JSON format. use '{}' if no data to transmit like query command.
 */
async function do_fetch_api(req_method, url, data, timeout = 10000) {
    controller = new AbortController();
    const signal = controller.signal;

    try {
        let response = await fetch(url, {
            body: JSON.stringify(data),
            headers: {"Content-Type":"application/json"},
            method: req_method,
            signal: signal,
        });
        if(response.ok)
            return Promise.resolve(response.json());
        else
            return Promise.reject(response);
    } catch (err) {
        console.log("err: "+err);
        console.log("err.name: "+err.name);
        const resp ={};
        resp.ok = false;
        resp.result = false;
        if(err.name === 'AbortError') {
            resp.statusText = "timeout";
        }else {
            resp.statusText = "fetch error";
        }
        throw resp;
    }

}

function do_logout(){
    do_fetch_api("POST", "/cgi-bin/cgi/logout_req.cgi", '{}')
    .then(response => {
        if(response.result){
            top.location.href = "/";
        }
    }).catch(response => {
        console.log("Error status: "+ response.status);
    });
}

function revise_generic_modal_content(headerText, withCloseBtn, bodyText, btnText, pin_field = false){
    document.getElementById('_headerText').innerHTML = headerText;
    if(false == withCloseBtn)
        document.getElementById('_headerCloseBtn').style.display = "none";
    if(false == pin_field)
        document.getElementById('_pin_area').style.display = "none";
    document.getElementById('_generic_modal_text').innerHTML = bodyText;
    document.getElementById('_footerBtnText').innerHTML = btnText;
    document.getElementById('_footerBtnText').setAttribute("data-bs-dismiss", "modal");
    document.getElementById('_footerBtnText').onclick='';
}

function show_alert(){
    const modal_list = document.querySelectorAll(".modal");
    for(var i=0 ; i<modal_list.length ; i++){
        var _modal_tmp = bootstrap.Modal.getOrCreateInstance(modal_list[i]);
        _modal_tmp.hide();
    }

    document.getElementById('_genericModal').addEventListener('hidden.bs.modal', function (event) {
        top.location.href = "/";
    });
    var _mySesModal = bootstrap.Modal.getOrCreateInstance(document.getElementById('_genericModal'));
    _mySesModal.show();
}
function cancel_login_query(){
	clearTimeout(_glbLoginQueryTid);
}
function do_login_query(){
    do_fetch_api("POST", "/cgi-bin/cgi/login_query.cgi", '{}')
    .then(response => {
        switch(response.login){
            case 2:
                revise_generic_modal_content('Logout',Boolean(1),'Your session is logging out due to expiration.', 'OK');
                show_alert();
                break;
            case 3:
                revise_generic_modal_content('Logout',Boolean(1),'Your session is logging out because another user also logged in as administrator.', 'OK');
                show_alert();
                break;
            default:
                //Move to finally
        }
    }).catch(response => {
        console.log.bind(console);
    }).finally(() => {
        _glbLoginQueryTid = setTimeout(do_login_query, 5000);
    });
}
function menuOnLoad(_pageName)
{
    var pageFound = 0;

    var ul = document.getElementById("_mySearchMenu");
    var ulPop = document.getElementById("_myPopSearchMenu");

    /* display menu item or not if it is bridge mode */
    var _liNodeLength = document.getElementById("_myNavbarMenuMain").getElementsByTagName("LI").length;
    var _liNodes = document.getElementById("_myNavbarMenuMain").getElementsByTagName("LI");

    for(var _i=0;_i<_liNodeLength;_i++)
    {
        if(_liNodes[_i].hasAttribute("li-br-hidden"))
        {
            if("1" == _liNodes[_i].getAttribute("li-br-hidden"))
            {
                _liNodes[_i].style.display = "none";
            }
        }
        if(_liNodes[_i].hasAttribute("li-br-display-only"))
        {
            if("0" == _liNodes[_i].getAttribute("li-br-display-only"))
            {
                _liNodes[_i].style.display = "none";
            }
        }
    }

    /* locate the same href matched current html file name */
    var _aNodeLength = document.getElementById("_myNavbarMenuMain").getElementsByTagName("A").length;
    var _aNodes = document.getElementById("_myNavbarMenuMain").getElementsByTagName("A");

    for(var _i=0,_aid, hrefAttr;_i<_aNodeLength;_i++)
    {
        /* Record latest node with data-bs-target attribute, we need it to do collapse() */
        if(_aNodes[_i].hasAttribute("data-bs-target"))
        {
            _aid = _aNodes[_i];
        }
        hrefAttr = _aNodes[_i].getAttribute("href");
        if(_pageName == hrefAttr.substr(hrefAttr.lastIndexOf("/") + 1))
        {
            /* Found href matched, call collapse and display selectDot. */
            var _parentId = _aid.getAttribute("data-bs-target");
            _parentId = _parentId.substr(_parentId.lastIndexOf("#") + 1);
            document.getElementById(_parentId).classList.add('show');
            /* Assume img element is an immediately following element */
            _aNodes[_i].firstElementChild.style.visibility = "visible";
            /* Display navigation ul menu in the end. */
            document.getElementById("_myNavbarMenuUl").classList.remove('d-none');

            document.getElementById("_mainContentTitle").innerHTML = _aNodes[_i].getAttribute("data-title");
            pageFound = 1;
        }
        /* create search items list */
        if(_aNodes[_i].hasAttribute("data-title") && ('none' != _aNodes[_i].parentElement.style.display))
        {
            var linode = document.createElement("LI");                 // Create a <li> node
            var anode = document.createElement("A");         // Create a text node
            var datatitle = document.createTextNode(_aNodes[_i].getAttribute("data-title"));
            anode.setAttribute("href", _aNodes[_i].getAttribute("href"));
            anode.appendChild(datatitle);
            linode.appendChild(anode);
            ul.appendChild(linode.cloneNode(true));
            ulPop.appendChild(linode);
        }
    }
    if(pageFound == 0)
    {
        /* Display navigation ul menu in the end. */
        document.getElementById("_myNavbarMenuUl").classList.remove('d-none');
        document.getElementById("_mainContentTitle").innerHTML = _pageName;
    }

    /* Fix Mantis #5018: [JIO] The Account menu should be hide after we click other place on WEB-UI */
    document.getElementById('_myHeadline').addEventListener('click', function(event) {
        if(!( event.target.hasAttribute("src")
            && (event.target.src.endsWith("iconUser.svg")
                || event.target.src.endsWith("iconUserWhite.svg")))){
            if(false == document.getElementById("_myLoginMenu").classList.contains("d-none"))
                document.getElementById("_myLoginMenu").classList.toggle("d-none");
        }
    })

    /* Every page is calling menuOnLoad(), insert a timer function here because I do not want to modify template on every page. */
    _glbLoginQueryTid = setTimeout(do_login_query, 5000);
}

function _dismissMenuList(event)
{
    if(event.target.tagName != 'INPUT' || event.target.tagName != 'A')
    {
        ul = document.getElementById("_mySearchMenu");
        li = ul.getElementsByTagName("li");
        for (i = 0; i < li.length; i++) {
            li[i].style.display = "none";
        }
        window.removeEventListener("click", _dismissMenuList);
        _glbClickEventEstablished = 0;
    }
}

function mySearchFunction(input_id, menuList_id) {
    var input, filter, ul, li, a, i;

    input = document.getElementById(input_id);
    filter = input.value.toUpperCase();
    ul = document.getElementById(menuList_id);
    li = ul.getElementsByTagName("li");
    for (i = 0; i < li.length; i++) {
        a = li[i].getElementsByTagName("a")[0];
        //console.log("innerHTML: ["+a.innerHTML+"]");
        if (a.innerHTML.toUpperCase().indexOf(filter) > -1) {
            li[i].style.display = "block";
        } else {
            li[i].style.display = "none";
        }
    }
    if((0 == _glbClickEventEstablished) && (input_id == "_mySearch"))
    {
        _glbClickEventEstablished = 1;
        window.addEventListener("click", _dismissMenuList);
    }
}

function _mainContentSearch()
{
    document.getElementById("_mySearch").focus();
}

/**
 * Redirect top to target page.
 * @param page: target page
 */
function redirect_top(page)
{
  top.location.href = page;
}

//Validate IPaddress and MAC
function checkMACFormat(mac_str) {
    regex=/^([0-9a-f]{2}([:]|$)){6}$|([0-9a-f]{4}([.]|$)){3}$/i;
    if (regex.test(mac_str)) {return true;}
    else {return false;}
}
function validateIPaddress(ipaddress)
{
    if (/^(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$/.test(ipaddress))
    {
        return (true)
    }
    return (false)
}
function validatePhoneNum(phoneNum)
{
    if (/^[\+]?[0-9]{8,20}$/im.test(phoneNum))
    {
        return (true)
    }
    return (false)
}
function validateCommonAPN(apn)
{
    if (/^([a-zA-Z0-9]+\.){0,3}[a-zA-Z0-9]{1,}$/g.test(apn))
    {
        return (true)
    }
    return (false)
}
function validateDeviceNameStr(s) {
    var i;
    var device_no_allow_letter = "`~!@#$%^&*()=+_[]{}\|;:.'\",<>/?";

    for (i = 0; i < s.length; i++) {
        var c = s.charAt(i);
        if (device_no_allow_letter.indexOf(c) >= 0)
        {
            return false;
        }
    }
    return true;
}
function compareIP (ipB, ipE){
    var tmp1;
    var tmp2;
    tmp1 = ipB.split('.');
    tmp2 = ipE.split('.');
    for(var i=0 ; i<4 ; i++){
        if(parseInt(tmp1[i], 10) > parseInt(tmp2[i], 10)){
            return 1;
        }else if(parseInt(tmp1[i], 10) < parseInt(tmp2[i], 10)){
            return -1;
        }
    }
}
function cal_networkSegments (num){
    switch(num){
        case 128:
            return 128;//1000 0000 -> 256/(2^1) = 128
            break;
        case 192:
            return 64;//1100 0000 -> 256/(2^2) = 64
            break;
        case 224:
            return 32;
            break;
        case 240:
            return 16;
            break;
        case 248:
            return 8;
            break;
        case 252:
            return 4;
            break;
        case 254:
            return 2;
            break;
        case 255:
            return 1;
            break;
        default:
        return 0;
    }
}
function get_network_brosdcast_IP_classA (hostIp, subnetMask){
    var res = {}; //create javascript object;
    var tmp1;
    var tmp2;
    tmp1 = hostIp.split('.');
    tmp2 = subnetMask.split('.');
    var networkIP1 = tmp1[0];
    var brosdcastIP1 = tmp1[0];
    var tmpInt = 0;
    var networkIP2 = 0;
    var brosdcastIP2 = 0;
    if(parseInt(tmp2[1]) == 0){
        networkIP2 = 0;
        brosdcastIP2 = 255;
    }else{
        tmpInt = cal_networkSegments(parseInt(tmp2[1]));
        if(tmpInt == 0){
            res.result = false;
            return res;
        }
        networkIP2 = parseInt(tmp1[1]/tmpInt);
        networkIP2 = networkIP2*tmpInt;
        brosdcastIP2 = networkIP2 + tmpInt - 1;
    }
    var networkIP = '' + networkIP1 + '.' + networkIP2 + '.0.0';
    var brosdcastIP = '' + brosdcastIP1 + '.' + brosdcastIP2 + '.255.255';
    res.result = true;
    res.networkIP = networkIP;
    res.brosdcastIP = brosdcastIP;
    console.log('check ClassA: networkIP=' + networkIP + 'brosdcastIP=' + brosdcastIP);
    return res;
}
function checkIP_classA (hostIp, subnetMask){
    var res = {};
    res = get_network_brosdcast_IP_classA (hostIp, subnetMask);
    if(!res.result){
        return (false)
    }
    if((compareIP(hostIp, res.networkIP) == 1) && (compareIP(hostIp, res.brosdcastIP) == -1)){
        return (true)
    }else{
        return (false)
    }
}
function get_network_brosdcast_IP_classB (hostIp, subnetMask){
    var res = {}; //create javascript object;
    var tmp1;
    var tmp2;
    tmp1 = hostIp.split('.');
    tmp2 = subnetMask.split('.');
    var networkIP1 = tmp1[0];
    var brosdcastIP1 = tmp1[0];
    var networkIP2 = tmp1[1];
    var brosdcastIP2 = tmp1[1];
    var tmpInt = 0;
    var networkIP3 = 0;
    var brosdcastIP3 = 0;
    if(parseInt(tmp2[2]) == 0){
        networkIP3 = 0;
        brosdcastIP3 = 255;
    }else{
        tmpInt = cal_networkSegments(parseInt(tmp2[2]));
        if(tmpInt == 0){
            res.result = false;
            return res;
        }

        networkIP3 = parseInt(tmp1[2]/tmpInt);
        networkIP3 = networkIP3*tmpInt;
        brosdcastIP3 = networkIP3 + tmpInt - 1;
    }
    var networkIP = '' + networkIP1 + '.' + networkIP2 + '.' + networkIP3 + '.0';
    var brosdcastIP = '' + brosdcastIP1 + '.' + brosdcastIP2 + '.' + brosdcastIP3 + '.255';
    res.result = true;
    res.networkIP = networkIP;
    res.brosdcastIP = brosdcastIP;
    console.log('check ClassB: networkIP=' + networkIP + 'brosdcastIP=' + brosdcastIP);
    return res;
}
function checkIP_classB (hostIp, subnetMask){
    var res = {};
    res = get_network_brosdcast_IP_classB (hostIp, subnetMask);
    if(!res.result){
        return (false)
    }
    if((compareIP(hostIp, res.networkIP) == 1) && (compareIP(hostIp, res.brosdcastIP) == -1)){
        return (true)
    }else{
        return (false)
    }
}
function get_network_brosdcast_IP_classC (hostIp, subnetMask){
var res = {}; //create javascript object;
    var tmp1;
    var tmp2;
    tmp1 = hostIp.split('.');
    tmp2 = subnetMask.split('.');
    var networkIP1 = tmp1[0];
    var brosdcastIP1 = tmp1[0];
    var networkIP2 = tmp1[1];
    var brosdcastIP2 = tmp1[1];
    var networkIP3 = tmp1[2];
    var brosdcastIP3 = tmp1[2];
    var tmpInt = 0;
    var networkIP4 = 0;
    var brosdcastIP4 = 0;
    if(parseInt(tmp2[3]) == 0){
        networkIP4 = 0;
        brosdcastIP4 = 255;
    }else{
        tmpInt = cal_networkSegments(parseInt(tmp2[3]));
        if(tmpInt == 0){
            res.result = false;
            return res;
        }

        networkIP4 = parseInt(tmp1[3]/tmpInt);
        networkIP4 = networkIP4*tmpInt;
        brosdcastIP4 = networkIP4 + tmpInt - 1;
    }
    var networkIP = '' + networkIP1 + '.' + networkIP2 + '.' + networkIP3 + '.' + networkIP4;
    var brosdcastIP = '' + brosdcastIP1 + '.' + brosdcastIP2 + '.' + brosdcastIP3 + '.' + brosdcastIP4;
    res.result = true;
    res.networkIP = networkIP;
    res.brosdcastIP = brosdcastIP;
    console.log('check ClassC: networkIP=' + networkIP + 'brosdcastIP=' + brosdcastIP);
    return res;
}
function checkIP_classC (hostIp, subnetMask){
    var res = {};
    res = get_network_brosdcast_IP_classC (hostIp, subnetMask);
    if(!res.result){
        return (false)
    }
    if((compareIP(hostIp, res.networkIP) == 1) && (compareIP(hostIp, res.brosdcastIP) == -1)){
        return (true)
    }else{
        return (false)
    }
}
function mobile_CollapsibleAddListener(id) {
    var myCollapsible = document.getElementById(id);
    myCollapsible.addEventListener('hidden.bs.collapse', function () {
      // do something...
      console.log(this.id);
      var img = this.id+"-img";
      var header = this.id+"-header";
      if( document.getElementById(header) == null){
        console.log("Please add "+ header +" ID to card-header object");
      }else{
        document.getElementById(header).style.backgroundColor = 'var(--whiteColor)';
      }
      if(document.getElementById(img) == null){
        console.log("Please add "+ img +" ID to img object");
      }else{
        document.getElementById(img).src = "/images/iconOpenDown.svg";
      }
    });
    myCollapsible.addEventListener('shown.bs.collapse', function () {
      // do something...
      console.log(this.id);
      var img = this.id+"-img";
      var header = this.id+"-header";
      if( document.getElementById(header) == null){
        console.log("Please add "+ header +" ID to card-header object");
      }else{
        document.getElementById(header).style.backgroundColor = 'var(--selectBG)';
      }
      if(document.getElementById(img) == null){
        console.log("Please add "+ img +" ID to img object");
      }else{
        document.getElementById(img).src = "/images/iconCloseUp.svg";
      }
    });
}

function mobile_sms_CollapsibleAddListener(id, readStatus = 0) {
    var myCollapsible = document.getElementById(id);
    myCollapsible.addEventListener('hidden.bs.collapse', function () {
      // do something...
      console.log(this.id);
      var header = this.id+"-header";
      var label = this.id+"-date";
      var imgBtn = this.id+"-imgBtn";
      var aBtn = this.id+"-aBtn";
      if( document.getElementById(header) == null){
        console.log("Please add "+ header +" ID to card-header object");
      }else{
        if(readStatus == 4){
            document.getElementById(header).style.backgroundColor = 'var(--warningColor)';
        }else{
            document.getElementById(header).style.backgroundColor = 'var(--whiteColor)';
        }
      }
      if( document.getElementById(label) == null){
        console.log("Please add "+ label +" ID to label object");
      }else{
        document.getElementById(label).style = 'display:block;';
      }
      if( document.getElementById(imgBtn) == null){
        console.log("Please add "+ imgBtn +" ID to imgBtn object");
      }else{
        document.getElementById(imgBtn).style = 'display:none;';
      }
      if( document.getElementById(aBtn) == null){
        console.log("Please add "+ aBtn +" ID to aBtn object");
      }else{
        document.getElementById(aBtn).style = 'width: calc(100% - 39px);';
      }

    });
    myCollapsible.addEventListener('show.bs.collapse', function () {
      // do something...
      var header = this.id+"-header";
      var label = this.id+"-date";
      var imgBtn = this.id+"-imgBtn";
      var aBtn = this.id+"-aBtn";
      if( document.getElementById(header) == null){
        console.log("Please add "+ header +" ID to card-header object");
      }else{
        if(readStatus == 4){
            document.getElementById(header).style.backgroundColor = 'var(--warningColor)';
        }else{
            document.getElementById(header).style.backgroundColor = 'var(--selectBG)';
        }
      }
      if( document.getElementById(label) == null){
        console.log("Please add "+ label +" ID to label object");
      }else{
        document.getElementById(label).style = 'display:none;';
      }
      if( document.getElementById(imgBtn) == null){
        console.log("Please add "+ imgBtn +" ID to imgBtn object");
      }else{
        document.getElementById(imgBtn).style = 'display:inline-block;';
      }
      if( document.getElementById(aBtn) == null){
        console.log("Please add "+ aBtn +" ID to aBtn object");
      }else{
        document.getElementById(aBtn).style = 'width: calc(100% - 68px);';
      }
    });
}

/* JODU51741 ARGON LIGHT THEME - BEGIN */
(function (w, d) {
    "use strict";
    if (d.documentElement) {
        d.documentElement.classList.add("argon-light-theme");
        d.documentElement.style.colorScheme = "light";
    }
    if (d.head && !d.querySelector('link[href*="argon-odu-light.css"]')) {
        var l = d.createElement("link");
        l.rel = "stylesheet";
        l.href = "/css/argon-odu-light.css?v=3.2.0-nc2";
        l.setAttribute("data-argon-theme", "light");
        d.head.appendChild(l);
    }
    if (!w.JioArgonLightTheme && d.head && !d.querySelector('script[src*="argon-odu-light.js"]')) {
        var s = d.createElement("script");
        s.type = "text/javascript";
        s.src = "/js/argon-odu-light.js?v=3.2.0-nc2";
        s.async = false;
        d.head.appendChild(s);
    }
})(window, document);
/* JODU51741 ARGON LIGHT THEME - END */
