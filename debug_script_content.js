
var $jq=jQuery.noConflict();

(function($){
	if ( document.getElementById('inspect_video') ) {
		var videos = ['https://dhspiemp944fp.cloudfront.net/direct_inspection_a/Default/HLS/direct_inspection_a_360.m3u8',
			  'https://dhspiemp944fp.cloudfront.net/direct_inspection_b/Default/HLS/direct_inspection_b_360.m3u8',
			  'https://dhspiemp944fp.cloudfront.net/direct_inspection_c/Default/HLS/direct_inspection_c_360.m3u8',
			  'https://dhspiemp944fp.cloudfront.net/direct_inspection_d/Default/HLS/direct_inspection_d_360.m3u8']
		var player = window.player = videojs('inspect_video', {autoplay: true, loadingSpinner: false});
		player.src(
				{
					src: videos[Math.floor(Math.random() * videos.length)],
					type: 'application/x-mpegURL'
				});
		player.play();
	}
}($jq));

(function($){

//성능점검 (구,신)
var performanceCheck = {
	dataGroup: [
		{
			code: '002',
			name: 'hood',
			value: '후드',
			lank: '1',
			has_old: false
		},
		{
			code: '003',
			name: 'frontFenderLeft',
			value: '프론트 휀더(좌)',
			lank: '1',
			has_old: false
		},
		{
			code: '004',
			name: 'frontFenderRight',
			value: '프론트 휀더(우)',
			lank: '1',
			has_old: false
		},
		{
			code: '005',
			name: 'frontDoorLeft',
			value: '프론트 도어(좌)',
			lank: '1',
			has_old: false
		},
		{
			code: '006',
			name: 'rearDoorLeft',
			value: '리어 도어(좌)',
			lank: '1',
			has_old: false
		},
		{
			code: '007',
			name: 'frontDoorRight',
			value: '프론트 도어(우)',
			lank: '1',
			has_old: false
		},
		{
			code: '008',
			name: 'rearDoorRight',
			value: '리어 도어(우)',
			lank: '1',
			has_old: false
		},
		{
			code: '009',
			name: 'trunkLead',
			value: '트렁크 리드',
			lank: '1',
			has_old: false
		},
		{
			code: '011',
			name: 'frontPanel',
			value: '프론트 패널',
			lank: 'A',
			has_old: false
		},
		{
			code: '012',
			name: 'insidePanelLeft',
			value: '인사이드 패널(좌)',
			lank: 'A',
			has_old: false
		},
		{
			code: '013',
			name: 'insidePanelRight',
			value: '인사이드 패널(우)',
			lank: 'A',
			has_old: false
		},
		{
			code: '014',
			name: 'frontWheelHouseLeft',
			value: '프론트 휠하우스(좌)',
			lank: 'B',
			has_old: false
		},
		{
			code: '015',
			name: 'frontWheelHouseRight',
			value: '프론트 휠하우스(우)',
			lank: 'B',
			has_old: false
		},
		{
			code: '016',
			name: 'crossMember',
			value: '크로스 멤버',
			lank: 'A',
			has_old: false
		},
		{
			code: '017',
			name: 'dashPanel',
			value: '대쉬 패널',
			value_old: '프론트 대쉬 패널',
			lank: 'C',
			has_old: true
		},
		{
			code: '018',
			name: 'roofPanel',
			value: '루프 패널',
			lank: '2',
			has_old: false
		},
		{
			code: '019',
			name: 'floorPanel',
			value: '플로어 패널',
			lank: 'C',
			has_old: false
		},
		{
			code: '020',
			name: 'rearDashPanel',
			value: '리어 대쉬 패널',
			lank: '',
			has_old: false
		},
		{
			code: '021',
			name: 'rearWheelHouseLeft',
			value: '리어 휠하우스(좌)',
			lank: 'B',
			has_old: false
		},
		{
			code: '022',
			name: 'rearWheelHouseRight',
			value: '리어 휠하우스(우)',
			lank: 'B',
			has_old: false
		},
		{
			code: '023',
			name: 'trunkFloor',
			value: '트렁크 플로어',
			lank: 'A',
			has_old: false
		},
		{
			code: '024',
			name: 'rearPanel',
			value: '리어 패널',
			lank: 'A',
			has_old: false
		},
		{
			code: '025',
			name: 'quarterPanelLeft',
            value: '쿼터 패널(리어펜더)(좌)',
			lank: '2',
			has_old: false
		},
		{
			code: '026',
			name: 'quarterPanelRight',
            value: '쿼터 패널(리어펜더)(우)',
			lank: '2',
			has_old: false
		},
		{
			code: '027',
			name: 'sideSillPanelLeft',
			value: '사이드실 패널(좌)',
			lank: '2',
			has_old: false
		},
		{
			code: '028',
			name: 'sideSillPanelRight',
			value: '사이드실 패널(우)',
			lank: '2',
			has_old: false
		},
		{
			code: '029',
			name: 'pillarPanelFrontLeft',
			value: '필러 패널 A(좌)',
			value_old: '필러 패널(앞)(좌)',
			lank: 'B',
			has_old: true
		},
		{
			code: '030',
			name: 'pillarPanelMiddleLeft',
			value: '필러 패널 B(좌)',
			value_old: '필러 패널(중간)(좌)',
			lank: 'B',
			has_old: true
		},
		{
			code: '031',
			name: 'pillarPanelRearLeft',
			value: '필러 패널 C(좌)',
			value_old: '필러 패널(뒤)(좌)',
			lank: 'B',
			has_old: true
		},
		{
			code: '032',
			name: 'pillarPanelFrontRight',
			value: '필러 패널 A(우)',
			value_old: '필러 패널(앞)(우)',
			lank: 'B',
			has_old: true
		},
		{
			code: '033',
			name: 'pillarPanelMiddleRight',
			value: '필러 패널 B(우)',
			value_old: '필러 패널(중간)(우)',
			lank: 'B',
			has_old: true
		},
		{
			code: '034',
			name: 'pillarPanelRearRight',
			value: '필러 패널 C(우)',
			value_old: '필러 패널(중간)(우)',
			lank: 'B',
			has_old: true
		},
		{
			code: '035',
			name: 'rearSideMemberLeft',
			value: '리어 사이드 멤버(좌)',
			lank: 'B',
			has_old: false
		},
		{
			code: '036',
			name: 'frontSideMemberLeft',
			value: '프론트 사이드 멤버(좌)',
			lank: 'B',
			has_old: false
		},
		{
			code: '037',
			name: 'radiatorSupport',
			value: '라디에이터 서포트(볼트체결부품)',
			lank: '1',
			has_old: false
		},
		{
			code: '038',
			name: 'frontSideMemberRight',
			value: '프론트 사이드 멤버(우)',
			lank: 'B',
			has_old: false
		},
		{
			code: '039',
			name: 'rearSideMemberRight',
			value: '리어 사이드 멤버(우)',
			lank: 'B',
			has_old: false
		},
		{
			code: '040',
			name: 'packageTray',
			value: '패키지 트레이',
			lank: 'C',
			has_old: false
		}
	],

	initLankFlag: {
		lank1: false,
		lank2: false,
		lankA: false,
		lankB: false,
		lankC: false
	},

	init : function(value){
		this.cacheElement(value);
		this.setEvent(this.fnOldObject(this.data));
		this.fnHover();
		this.setText(); //자동차상태표시, 마크설명
	},
	cacheElement : function(value){
		this.point=['교환','판금/용접','부식','흠집','요철','손상'];
		this.count=[0,0,0,0,0,0];
		this.performanceHtml='';
		this.checkVer201806=value.versionCheck=='by201806'; //버전 체크 (구성능:by201806)
		this.data=value.data;
	},
	setText : function(data){
		var text='';
		var explan='';
		var img=$('.carimg_b');
		var imgSrc=(this.checkVer201806) ? '/images/pop/check/img_inspection02.gif' : '/images/pop/check/img_inspection02_new.gif';
		for(i=0; i<this.count.length; i++){
			if(this.checkVer201806) {
				if (i==2||i==3||i==5) continue;
			}
			var number=(this.count[i]==0) ? '없음' : this.count[i]+'개';
			var tag='<span class="txt"><span class="line_bar">|</span> '+this.point[i]+' : '+number+'</span>'
			var e='<span class="i'+Number(i+1)+'">'+this.point[i]+' <em>있음</em></span>';
			text+=tag;
			explan+=e;
		}
		img.attr('src',imgSrc);
		$('.detail_inspection_view>.performance_explan').html(explan);
	},
	setEvent : function(data){
		for(var key in data) {
			if(data.hasOwnProperty(key)){
				var value = data[key] != null ? data[key] : "";
				this.fnAction(key,value);
				this.fnMapToList(key,value);
			}
		}
		jQuery('#insresulteImg').html(this.performanceHtml);
	},
	fnAction : function(key,value){
		var stats=this.fnStats(key, value);
		if (stats) {
			var opt;
			if (key == "002" || key == "hood"){
				opt = { pos:'left:120px;top:47px', name:'후드' };
			}else if (key == "003" || key == "frontFenderLeft"){
				opt = { pos:'left:33px;top:66px', name:'프론트 휀더(좌)' };
			}else if (key == "004" || key == "frontFenderRight"){
				opt = { pos:'left:202px;top:66px', name:'프론트 휀더(우)' };
			}else if (key == "005" || key == "frontDoorLeft"){
				opt = { pos:'left:33px;top:115px', name:'프론트 도어(좌)' };
			}else if (key == "006" || key == "rearDoorLeft"){
				opt = { pos:'left:33px;top:165px', name:'리어 도어(좌)' };
			}else if (key == "007" || key == "frontDoorRight"){
				opt = { pos:'left:202px;top:115px', name:'프론트 도어(우)' };
			}else if (key == "008" || key == "rearDoorRight"){
				opt = { pos:'left:202px;top:165px', name:'리어 도어(우)' };
			}else if (key == "009" || key == "trunkLead"){
				opt = { pos:'left:120px;top:235px', name:'트렁크 리드' };
			}else if (key == "011" || key == "frontPanel"){
				opt = { pos:'left:514px;top:33px', name:'프론트 패널' };
			}else if (key == "012" || key == "insidePanelLeft"){
				opt = { pos:'left:480px;top:56px', name:'인사이드 패널(좌)', className:'right' };
			}else if (key == "013" || key == "insidePanelRight"){
				opt = { pos:'left:545px;top:56px', name:'인사이드 패널(우)', className:'left' };
			}else if (key == "014" || key == "frontWheelHouseLeft"){
				opt = { pos:'left:480px;top:77px', name:'프론트 휠하우스(좌)', className:'right' };
			}else if (key == "015" || key == "frontWheelHouseRight"){
				opt = { pos:'left:545px;top:77px', name:'프론트 휠하우스(우)', className:'left' };
			}else if (key == "016" || key == "crossMember"){
				opt = { pos:'left:514px;top:90px', name:'크로스 멤버' };
			}else if (key == "017" || key == "dashPanel"){
				opt = { pos:'left:514px;top:108px', name:'대쉬 패널', name201806:'프론트 대쉬 패널' };
			}else if (key == "018" || key == "roofPanel"){
				opt = { pos:'left:120px;top:170px', name:'루프 패널' };
			}else if (key == "019" || key == "floorPanel"){
				opt = { pos:'left:514px;top:145px', name:'플로어 패널' };
			}else if (key == "020" || key == "rearDashPanel"){ /* 구성능 */
				opt = { pos:'left:514px;top:184px', name:'리어 대쉬 패널' };
			}else if (key == "021" || key == "rearWheelHouseLeft"){
				opt = { pos:'left:478px;top:211px', name:'리어 휠하우스(좌)', className:'vertical' };
			}else if (key == "022" || key == "rearWheelHouseRight"){
				opt = { pos:'left:550px;top:211px', name:'리어 휠하우스(우)', className:'vertical' };
			}else if (key == "023" || key == "trunkFloor"){
				opt = { pos:'left:514px;top:217px', name:'트렁크 플로어', className:'vertical' };
			}else if (key == "024" || key == "rearPanel"){
				opt = { pos:'left:514px;top:240px', name:'리어 패널' };
			}else if (key == "025" || key == "quarterPanelLeft"){
				opt = { pos:'left:37px;top:211px', name:'쿼터 패널(리어펜더)(좌)' };
			}else if (key == "026" || key == "quarterPanelRight"){
				opt = { pos:'left:199px;top:211px', name:'쿼터 패널(리어펜더)(우)' };
			}else if (key == "027" || key == "sideSillPanelLeft"){
				opt = { pos:'left:4px;top:140px', name:'사이드실 패널(좌)' };
			}else if (key == "028" || key == "sideSillPanelRight"){
				opt = { pos:'left:233px;top:140px', name:'사이드실 패널(우)' };
			}else if (key == "029" || key == "pillarPanelFrontLeft"){
				opt = { pos:'left:455px;top:112px', name:'필러 패널 A(좌)', name201806:'필러 패널(앞)(좌)' };
			}else if (key == "030" || key == "pillarPanelMiddleLeft"){
				opt = { pos:'left:450px;top:142px', name:'필러 패널 B(좌)', name201806:'필러 패널(중간)(좌)' };
			}else if (key == "031" || key == "pillarPanelRearLeft"){
				opt = { pos:'left:458px;top:178px', name:'필러 패널 C(좌)', name201806:'필러 패널(뒤)(좌)' };
			}else if (key == "032" || key == "pillarPanelFrontRight"){
				opt = { pos:'left:573px;top:112px', name:'필러 패널 A(우)', name201806:'필러 패널(앞)(우)' };
			}else if (key == "033" || key == "pillarPanelMiddleRight"){
				opt = { pos:'left:575px;top:142px', name:'필러 패널 B(우)', name201806:'필러 패널(중간)(우)' };
			}else if (key == "034" || key == "pillarPanelRearRight"){
				opt = { pos:'left:569px;top:178px', name:'필러 패널 C(우)', name201806:'필러 패널(뒤)(우)' };
			}else if (key == "035" || key == "rearSideMemberLeft"){
				opt = { pos:'left:494px;top:217px', name:'리어 사이드 멤버(좌)', className:'vertical' };
			}else if (key == "036" || key == "frontSideMemberLeft"){
				opt = { pos:'left:497px;top:63px', name:'프론트 사이드 멤버(좌)', className:'vertical' };
			}else if (key == "037" || key == "radiatorSupport"){
				opt = { pos:'left:120px;top:13px', name:'라디에이터 서포트(볼트체결부품)' };
			}else if (key == "038" || key == "frontSideMemberRight"){
				opt = { pos:'left:528px;top:63px', name:'프론트 사이드 멤버(우)', className:'vertical' };
			}else if (key == "039" || key == "rearSideMemberRight"){
				opt = { pos:'left:535px;top:217px', name:'리어 사이드 멤버(우)', className:'vertical' };
			}else if (key == "040" || key == "packageTray"){
				opt = { pos:'left:514px;top:185px', name:'패키지 트레이' };
			}
			opt.stats = stats;
			opt.valueLength = value.length;
			this.performanceHtml += this.fnExplan(opt);
		}
	},
	sortValue : function (arr) {
		var info = {
			CHANGE: 0,
			METAL: 1,
			CORROSION: 2,
			SCRATCH: 3,
			HILLS: 4,
			DAMAGE: 5,
		};
		var newArr = [];
		var result = [];
		for (var i = 0; i < arr.length; i += 1) {
			newArr[info[arr[i]]] = arr[i];
		}
		for (var i = 0; i < newArr.length; i += 1) {
			if (newArr[i]) result.push(newArr[i]);
		}
		return result;
	},
	fnStats : function(key, value){
		var tag='';
		var convertValue = this.sortValue(value);
		for(var i=0; i<convertValue.length; i++){
			switch (convertValue[i]){
				case "CHANGE" :
					tag = tag+'<span class="i1">'+this.point[0]+' <em>있음</em></span>';
					this.count[0]+=1;
					break;
				case "METAL" :
					tag = tag+'<span class="i2">'+this.point[1]+' <em>있음</em></span>';
					this.count[1]+=1;
					break;
				case "CORROSION" :
					tag = tag+'<span class="i3">'+this.point[2]+' <em>있음</em></span>';
					this.count[2]+=1;
					break;
				case "SCRATCH" :
					tag = tag+'<span class="i4">'+this.point[3]+' <em>있음</em></span>';
					this.count[3]+=1;
					break;
				case "HILLS" :
					tag = tag+'<span class="i5">'+this.point[4]+' <em>있음</em></span>';
					this.count[4]+=1;
					break;
				case "DAMAGE" :
					tag = tag+'<span class="i6">'+this.point[5]+' <em>있음</em></span>';
					this.count[5]+=1;
					break;
			}
		}
		return tag;
	},
	fnMapToStats : function(key, value){
		var tag='';
		var convertValue = this.sortValue(value);
		for(i=0; i<convertValue.length; i++){
			switch (convertValue[i]){
				case "CHANGE" :
					tag = tag+'<span class="i1">'+this.point[0]+'</span>';
					this.count[0]+=1;
					break;
				case "METAL" :
					tag = tag+'<span class="i2">'+this.point[1]+'</span>';
					this.count[1]+=1;
					break;
				case "CORROSION" :
					tag = tag+'<span class="i3">'+this.point[2]+'</span>';
					this.count[4]+=1;
					break;
				case "SCRATCH" :
					tag = tag+'<span class="i4">'+this.point[3]+'</span>';
					this.count[2]+=1;
					break;
				case "HILLS" :
					tag = tag+'<span class="i5">'+this.point[4]+'</span>';
					this.count[3]+=1;
					break;
				case "DAMAGE" :
					tag = tag+'<span class="i6">'+this.point[5]+'</span>';
					this.count[5]+=1;
					break;
			}
		}
		return tag;
	},
	fnMapToList: function(key, value){
		var data = this.dataGroup,
			leng = data.length,
			current = null,
			lank = '',
			val = '',
			target = null,
			stats= this.fnMapToStats(key, value);

		if(stats){
			for(var i=0; i<leng; i++){
				if((key === data[i].code) || (key === data[i].name)){
					current = data[i];
					break;
				}
			}
		}

		if(current != null) {
			lank = current.lank;
			target = $('.uiListLank' + lank);
			val = current.value;

			var lankFlag = this.initLankFlag['lank' + lank];

			if (!lankFlag) {
				lankFlag = true;
				target.find('.uiLankNone').remove();
			}

			target.append('<li><strong class="tit_part">' + val + '</strong>' + '<div class="txt_state">' + stats + '</div></li>');
		}
	},
	fnExplan : function(o){
		var title = (o.name201806&&this.checkVer201806) ? o.name201806 : o.name;
		var conditionClass = o.className ? ' '+o.className : '';
		if (o.valueLength == 2) conditionClass += ' two';
		if (o.valueLength > 2) conditionClass += ' three';
		return '<a href="#p" class="i'+conditionClass+'" style="'+o.pos+'"><em class="t">'+title+'</em><em class="performance_explan">'+o.stats+'</em></a>'
	},
	fnHover : function(){
		var link=$('.detail_inspection_view .iconarea a');
		$('.container').append('<div class="uitooltip uitooltip_performance_explan"><div class="uitooltip_box"><strong class="option_ttl"></strong><p class="option_desc"></p></div></div>');
		var optionLayer=$('.uitooltip_performance_explan');
		var checkOptionTime;
		link.on('mouseover focus',function() {
			clearTimeout(checkOptionTime);
			var tg=$(this);
			checkOptionTime=setTimeout(function(){
				optionLayer.find('.option_desc').html('');
				var obj=tg.find('.performance_explan');
				if (obj.length) {
					var optionHover=[tg.find('.t').text(),obj.clone()];
					optionLayer.find('.option_ttl').text(optionHover[0]);
					if (obj.find('span').size() > 2) optionLayer.find('.option_desc').html(optionHover[1]);
					uiTooltip.init({obj:'.uitooltip_performance_explan',btn:tg,hover:true,bothMargin:-5,postop:true,baseDiv:'.body'});
				}
			},500);
		}).on('mouseleave blur',function(e){
			clearTimeout(checkOptionTime);
		});
	},
	fnOldObject : function(data){
		if ("crossMember" in data) {
			return data;
		}else{
			var old={};
			for(i=0; i<data.length; i++){
				var x=data[i].split("_");
				old[x[0]]=this.rtOldValue(x[1]);
			}
			return old;
		}
	},
	rtOldValue : function(value){
		//1:교환 | 2:판금,용접 | 3:부식 | 4:교환+부식 | 5:판금,용접+부식
		var o=[];
		if (value==1) {
			o=['CHANGE'];
		}else if (value==2) {
			o=['METAL'];
		}else if (value==3) {
			o=['CORROSION'];
		}else if (value==4) {
			o=['CHANGE','CORROSION'];
		}else if (value==5) {
			o=['METAL','CORROSION'];
		}
		return o;
	}
}

//신성능
performanceCheck.init({
	data : {"hood":["CHANGE"],"frontFenderLeft":["CHANGE"],"frontFenderRight":["CHANGE"],"frontDoorLeft":["CHANGE"],"frontDoorRight":null,"rearDoorLeft":["CHANGE"],"rearDoorRight":null,"trunkLead":null,"radiatorSupport":["CHANGE"],"roofPanel":null,"quarterPanelLeft":["CHANGE"],"quarterPanelRight":null,"sideSillPanelLeft":null,"sideSillPanelRight":null,"frontPanel":null,"crossMember":null,"crossMemberType1":null,"insidePanelLeft":["CHANGE"],"insidePanelRight":null,"rearPanel":null,"trunkFloor":null,"frontSideMemberLeft":null,"frontSideMemberRight":null,"rearSideMemberLeft":null,"rearSideMemberRight":null,"frontWheelHouseLeft":["CHANGE"],"frontWheelHouseRight":null,"rearWheelHouseLeft":null,"rearWheelHouseRight":null,"pillarPanelFrontLeft":null,"pillarPanelMiddleLeft":null,"pillarPanelRearLeft":["CHANGE"],"pillarPanelFrontRight":null,"pillarPanelMiddleRight":null,"pillarPanelRearRight":null,"packageTray":null,"dashPanel":null,"floorPanel":null}
});

}($jq));
