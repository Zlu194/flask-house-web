from flask import Blueprint, render_template, jsonify, request
from models import House, User, Recommend
from sqlalchemy import func
from _datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
import numpy as np
from settings import db
from utils.pearson_recommend import recommend

detail_page = Blueprint('detail_page', __name__)


# @detail_page.route('/house/<int:hid>')
# def detail(hid):
#     house = House.query.get(hid)
#     return render_template('detail_page.html', house=house)


def deal_traffic_txt(word):
    if len(word) == 0 or word is None:
        return '暂无信息！'
    else:
        return word


detail_page.add_app_template_filter(deal_traffic_txt, 'dealNone')


@detail_page.route('/house/<int:hid>')
def detail(hid):
    house = House.query.get(hid)
    facilities_str = house.facilities
    facilities_list = facilities_str.split('-')
    name = request.cookies.get('name')
    recommend_li = []
    if name:
        user = User.query.filter(User.name == name).first()
        seen_id_str = user.seen_id
        if seen_id_str:
            seen_id_list = seen_id_str.split(',')
            set_id = set([int(i) for i in seen_id_list])
            if hid not in set_id:
                new_seen_id_str = seen_id_str + ',' + str(hid)
                user.seen_id = new_seen_id_str
                db.session.commit()
        else:
            user.seen_id = str(hid)
            db.session.commit()
        info = Recommend.query.filter(Recommend.user_id == user.id,
                                      Recommend.house_id == house.id).first()
        if info:
            new_score = info.score + 1
            info.score = new_score
            db.session.commit()
        else:
            new_info = Recommend(user_id=user.id, house_id=house.id,
                                 title=house.title, address=house.address,
                                 block=house.block, score=1)
            db.session.add(new_info)
            db.session.commit()

        result = recommend(user.id)
        if result:
            for recommend_hid, recommend_num in result:
                recommend_house = House.query.get(int(recommend_hid))
                recommend_li.append(recommend_house)
        else:
            ordinary_recommend = House.query.filter(
                House.address == house.address).order_by(
                House.page_views.desc()).all()
            if len(ordinary_recommend) > 6:
                recommend_li = ordinary_recommend[:6]
            else:
                recommend_li = ordinary_recommend
    else:
        ordinary_recommend = House.query.filter(
            House.address == house.address).order_by(
            House.page_views.desc()).all()
        if len(ordinary_recommend) > 6:
            recommend_li = ordinary_recommend[:6]
        else:
            recommend_li = ordinary_recommend
    return render_template('detail_page.html', house=house,
                           facilities=facilities_list, recommend_li=recommend_li)


@detail_page.route('/get/piedata/<block>')
def return_pie_data(block):
    result = House.query.with_entities(House.rooms,
                                       func.count()).filter(House.block == block).group_by(
        House.rooms).order_by(func.count().desc()).all()
    data = []
    for one_house in result:
        data.append({'name': one_house[0], 'value': one_house[1]})
    return jsonify({'data': data})


@detail_page.route('/get/columndata/<block>')
def return_bar_data(block):
    result = House.query.with_entities(House.address,
                                       func.count()).filter(House.block == block).group_by(
        House.address).order_by(func.count().desc()).all()
    name_list = []
    num_list = []
    for addr, num in result:
        residence_name = addr.split('-', 1)[1]
        name_list.append(residence_name)
        num_list.append(num)
    if len(name_list) > 20:
        data = {'name_list_x': name_list[:20], 'num_list_y': num_list[:20]}
    else:
        data = {'name_list_x': name_list, 'num_list_y': num_list}
    return jsonify({'data': data})


@detail_page.route('/get/brokenlinedata/<block>')
def return_brokenline_data(block):
    time_stamp = House.query.filter(House.block ==
                                    block).with_entities(House.publish_time).all()
    time_stamp.sort(reverse=True)
    date_li = []
    for i in range(1, 14):
        latest_release = datetime.fromtimestamp(int(time_stamp[0][0]))
        day = latest_release + timedelta(days=-i)
        date_li.append(day.strftime("%m-%d"))
    date_li.reverse()

    result = House.query.with_entities(func.avg(
        House.price / House.area)).filter(House.block == block,
                                          House.rooms == '1室1厅').group_by(
        House.publish_time).order_by(House.publish_time).all()
    data = []
    for i in result[-14:]:
        data.append(round(i[0], 2))

    result1 = House.query.with_entities(
        func.avg(House.price / House.area)).filter(
        House.block == block, House.rooms == '2室1厅').group_by(
        House.publish_time).order_by(House.publish_time).all()
    data1 = []
    for i in result1[-14:]:
        data1.append(round(i[0], 2))

    result2 = House.query.with_entities(func.avg(
        House.price / House.area)).filter(House.block == block,
                                          House.rooms == '2室2厅').group_by(
        House.publish_time).order_by(House.publish_time).all()
    data2 = []
    for i in result2[-14:]:
        data2.append(round(i[0], 2))

    result3 = House.query.with_entities(func.avg(
        House.price / House.area)).filter(House.block == block,
                                          House.rooms == '3室2厅').group_by(
        House.publish_time).order_by(House.publish_time).all()
    data3 = []
    for i in result3[-14:]:
        data3.append(round(i[0], 2))
    return jsonify({'data': {'1室1厅': data, '2室1厅': data1,
                             '2室2厅': data2, '3室2厅': data3,
                             'date_li': date_li}})


def linear_model_main(X_parameter, Y_parameter, predict_value):
    regr = LinearRegression()
    regr.fit(X_parameter, Y_parameter)
    predict_value = np.array([predict_value]).reshape(-1, 1)
    predict_outcome = regr.predict(predict_value)
    return predict_outcome


@detail_page.route('/get/scatterdata/<block>')
def return_scatter_data(block):
    result = House.query.with_entities(func.avg(House.price /
                                                House.area)).filter(House.block == block).group_by(
        House.publish_time).order_by(House.publish_time).all()
    time_stamp = House.query.filter(
        House.block == block).with_entities(House.publish_time).all()
    time_stamp.sort(reverse=True)
    date_li = []
    for i in range(1, 30):
        latest_release = datetime.fromtimestamp(int(time_stamp[0][0]))
        day = latest_release + timedelta(days=-i)
        date_li.append(day.strftime("%m-%d"))
    date_li.reverse()
    data = []
    x = []
    y = []
    for index, i in enumerate(result):
        x.append([index])
        y.append(round(i[0], 2))
        data.append([index, round(i[0], 2)])
    predict_value = len(data)
    predict_outcome = linear_model_main(x, y, predict_value)
    p_outcome = round(predict_outcome[0], 2)
    data.append([predict_value, p_outcome])
    return jsonify({'data': {'data-predict': data, 'date_li': date_li}})
